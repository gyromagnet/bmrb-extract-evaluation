"""Enforce evaluation ownership without requiring adjacent source checkouts."""

from __future__ import annotations

import ast
from pathlib import Path

import bmrb_extract


def main() -> None:
    for package in (Path(__file__).parent, Path(bmrb_extract.__file__).parent):
        forbidden = (
            ("scripts",) if package.name == "bmrb_extract_evaluation" else ("scripts", "bmrb_extract_evaluation")
        )
        for source in sorted(package.rglob("*.py")):
            tree = ast.parse(source.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                names = []
                if isinstance(node, ast.Import):
                    names = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom) and node.module:
                    names = [node.module]
                if isinstance(node, (ast.Import, ast.ImportFrom)) and any(
                    name.split(".")[0] in forbidden for name in names
                ):
                    msg = f"Forbidden cross-boundary import in {source.name}:{node.lineno}"
                    raise ValueError(msg)
    print("Evaluation and backend import boundaries passed")


if __name__ == "__main__":
    main()
