"""Derive a companion STAR by removing entire spectral peak saveframes."""

import argparse
from pathlib import Path

from bmrb_extract_evaluation.corpus_shift_preservation import _Lexer


def without_peaks(payload: bytes) -> tuple[bytes, list[dict]]:
    lines = payload.splitlines(keepends=True)
    tokens = _Lexer(payload.decode("utf-8")).tokenize()
    retained = []
    removed = []
    start = 0
    for index, token in enumerate(tokens):
        if not token.bare or not token.value.lower().startswith("save_"):
            continue
        if token.value.lower() != "save_":
            if start:
                raise ValueError(f"Nested saveframe at line {token.line}")
            start = index
            continue
        if not start:
            raise ValueError(f"Unmatched saveframe close at line {token.line}")
        frame = tokens[start:index]
        categories = [
            frame[i + 1].value.lower()
            for i, field in enumerate(frame[:-1])
            if field.bare and field.value.lower().endswith(".sf_category")
        ]
        if "spectral_peak_list" in categories:
            begin = frame[0].line - 1
            if lines[begin].strip().decode() != frame[0].value or lines[token.line - 1].strip().lower() != b"save_":
                raise ValueError(f"Saveframe delimiters are not on exclusive lines: {frame[0].value}")
            removed.append({"saveframe": frame[0].value[5:], "inclusive_lines": [begin + 1, token.line]})
        start = 0
    if start:
        raise ValueError("Unterminated saveframe")
    cursor = 0
    for item in removed:
        first, last = item["inclusive_lines"]
        retained.extend(lines[cursor : first - 1])
        cursor = last
    retained.extend(lines[cursor:])
    view = b"".join(retained)
    names = {"$" + item["saveframe"].lower() for item in removed}
    if any(token.bare and token.value.lower() in names for token in _Lexer(view.decode()).tokenize()):
        raise ValueError("A retained frame refers to a removed spectral peak frame")
    return view, removed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    view, removed = without_peaks(args.source.read_bytes())
    with args.output.open("xb") as stream:
        stream.write(view)
    print(removed)
