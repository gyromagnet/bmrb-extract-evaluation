"""Packaged official corpus contract and read-only readiness audit."""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import re
import tomllib
from collections import Counter
from dataclasses import asdict, dataclass
from importlib.resources import files
from pathlib import Path


@dataclass(frozen=True)
class Requirement:
    id: str
    group: str
    intent: str
    packet_ids: tuple[str, ...]
    blockers: tuple[str, ...]
    regression_tests: tuple[str, ...]


@dataclass(frozen=True)
class Contract:
    scope_id: str
    scope_sha256: str
    catalog_sha256: str
    dimensions: tuple[str, ...]
    requirements: tuple[Requirement, ...]

    @property
    def packet_ids(self) -> frozenset[str]:
        return frozenset(packet for case in self.requirements for packet in case.packet_ids)

    def blockers(self, packet: str) -> tuple[str, ...]:
        return tuple(sorted({b for r in self.requirements if packet in r.packet_ids for b in r.blockers}))


def _mapping(value: object) -> dict[str, object]:
    if not isinstance(value, dict) or any(not isinstance(key, str) for key in value):
        msg = "Expected a JSON/TOML object with string keys"
        raise ValueError(msg)
    return dict(value)


def _string(value: object) -> str:
    if not isinstance(value, str) or not value:
        msg = "Expected a nonempty string"
        raise ValueError(msg)
    return value


def _strings(value: object) -> tuple[str, ...]:
    if not isinstance(value, list):
        msg = "Expected a string array"
        raise TypeError(msg)
    return tuple(_string(item) for item in value)


def slug(label: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")


def load_contract() -> Contract:
    resource = files("bmrb_extract_evaluation").joinpath("data")
    scope_bytes = resource.joinpath("scope-v1.toml").read_bytes()
    catalog_bytes = resource.joinpath("official-cases.json").read_bytes()
    scope = tomllib.loads(scope_bytes.decode("utf-8"))
    catalog = _mapping(json.loads(catalog_bytes))
    if scope["schema_version"] != 1 or catalog["schema_version"] != 1 or scope["status"] != "official":
        msg = "Unsupported official contract schema or status"
        raise ValueError(msg)
    if scope["scope_id"] != catalog["scope_id"]:
        msg = "Scope and official catalog identities differ"
        raise ValueError(msg)
    records = catalog["requirements"]
    if not isinstance(records, list):
        msg = "Official catalog requires a requirements array"
        raise TypeError(msg)
    requirements = tuple(_requirement(record) for record in records)
    ids = [r.id for r in requirements]
    if len(ids) != len(set(ids)):
        msg = "Duplicate official requirement ID"
        raise ValueError(msg)
    _validate_scope(scope, requirements)
    return Contract(
        _string(scope["scope_id"]),
        hashlib.sha256(scope_bytes).hexdigest(),
        hashlib.sha256(catalog_bytes).hexdigest(),
        _strings(scope["evidence"]["required_dimensions"]),
        requirements,
    )


def _requirement(value: object) -> Requirement:
    row = _mapping(value)
    requirement = Requirement(
        id=_string(row["id"]),
        group=_string(row["group"]),
        intent=_string(row["intent"]),
        packet_ids=_strings(row["packet_ids"]),
        blockers=_strings(row["blockers"]),
        regression_tests=_strings(row["regression_tests"]),
    )
    if requirement.intent not in {"positive", "negative"}:
        msg = "Unknown requirement intent"
        raise ValueError(msg)
    if any(not re.fullmatch(r"[a-z0-9][a-z0-9-]*", packet) for packet in requirement.packet_ids):
        msg = "Unsafe packet ID in official catalog"
        raise ValueError(msg)
    return requirement


def _validate_scope(scope: dict, requirements: tuple[Requirement, ...]) -> None:
    expected: set[str] = set()
    for category, key in (("restraints", "required_restraint_families"), ("peaks", "required_peak_families")):
        for family in scope["readers"][key]:
            expected.update((f"reader/{category}/{slug(family)}", f"negative/reader/{category}/{slug(family)}"))
    for section, key, prefix in (
        ("workflows", "required", "workflow"),
        ("scientific_content", "required", "science"),
        ("negative_controls", "required", "negative"),
        ("readers", "capability_inventory_extensions", "capability"),
    ):
        expected.update(f"{prefix}/{slug(name)}" for name in scope[section][key])
    expected.update(f"coordinates/{name}" for name in scope["workflows"]["coordinate_formats"])
    expected.update(f"peaks/{dimension}d" for dimension in scope["scientific_content"]["peak_dimensions"])
    expected.update(f"original-source/{name}" for name in scope["workflows"]["required"])
    expected.update(f"original-source/reader/{slug(name)}" for name in scope["pairing"]["required_common_restraints"])
    expected.update(
        f"unified/{format_name}/{variant}"
        for format_name in ("nef", "nmr-star")
        for variant in scope["workflows"]["unified_peak_variants"]
    )
    expected.update(("replacement/unchanged", "replacement/changed"))
    pairing = scope["pairing"]
    pairs = set(itertools.product(pairing["required_common_restraints"], pairing["required_common_peaks"]))
    pairs.update(tuple(pair) for pair in pairing["additional_required_pairs"])
    expected.update(f"pair/{slug(a)}/{slug(b)}" for a, b in pairs)
    actual = {r.id for r in requirements}
    actual_pairs = {r.id for r in requirements if r.group == "interaction"}
    if not expected.issubset(actual) or len(actual_pairs) != len(pairs):
        msg = "Official catalog does not cover the scope obligations"
        raise ValueError(msg)
    if len(pairs) != pairing["required_selected_pairs"]:
        msg = "Selected interaction count differs from scope"
        raise ValueError(msg)


def write_index(out: Path, packet_ids: list[str], *, suite_kind: str) -> None:
    contract = load_contract()
    if suite_kind == "official" and not set(packet_ids).issubset(contract.packet_ids):
        msg = "Unregistered packet in official build"
        raise ValueError(msg)
    record = {
        "schema_version": 1,
        "suite_kind": suite_kind,
        "scope_id": contract.scope_id,
        "scope_sha256": contract.scope_sha256,
        "catalog_sha256": contract.catalog_sha256,
        "packet_manifests": {p: _digest(out / p / "packet.json") for p in sorted(packet_ids)},
        "requirements": [asdict(r) for r in contract.requirements],
    }
    (out / "test-set.json").write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verified_index(out: Path) -> dict[str, object]:
    index = _mapping(json.loads((out / "test-set.json").read_text(encoding="utf-8")))
    contract = load_contract()
    if (index.get("scope_id"), index.get("scope_sha256"), index.get("catalog_sha256")) != (
        contract.scope_id,
        contract.scope_sha256,
        contract.catalog_sha256,
    ):
        msg = "Built test set uses a different contract; rebuild in a fresh output directory"
        raise ValueError(msg)
    return index


def execution_blockers(out: Path, packet_id: str) -> tuple[str, ...]:
    if not (out / "test-set.json").exists():
        return ()  # Legacy explicit packet directories retain their pre-contract behavior.
    index = verified_index(out)
    if index["suite_kind"] != "official":
        return ()
    manifests = _mapping(index["packet_manifests"])
    if packet_id not in manifests or manifests[packet_id] != _digest(out / packet_id / "packet.json"):
        msg = "Packet manifest differs from official test-set identity"
        raise ValueError(msg)
    return load_contract().blockers(packet_id)


@dataclass(frozen=True)
class PacketState:
    packet_id: str
    integrity: str
    client: str
    reason: str


def _integrity(folder: Path) -> None:
    data = _mapping(json.loads((folder / "packet.json").read_text(encoding="utf-8")))
    inputs = data["files"]
    if not isinstance(inputs, list) or not inputs:
        msg = "Packet has no input inventory"
        raise ValueError(msg)
    for value in inputs:
        row = _mapping(value)
        source = (folder / _string(row.get("path"))).resolve()
        if not source.is_relative_to(folder.resolve()):
            msg = "Packet input escapes its directory"
            raise ValueError(msg)
        if source.stat().st_size != row["size"] or _digest(source) != row["sha256"]:
            msg = "Packet input size/checksum mismatch"
            raise ValueError(msg)


def _client_results(out: Path) -> dict[str, dict[str, object]]:
    path = out / "check-results.json"
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        msg = "Client results must be an array"
        raise TypeError(msg)
    rows = [_mapping(row) for row in data]
    return {_string(row["packet"]): row for row in rows}


def _packet_state(
    out: Path, packet: str, index: dict[str, object], checks: dict[str, dict[str, object]]
) -> PacketState:
    folder = out / packet
    if not (folder / "packet.json").exists():
        return PacketState(packet, "missing", "not-evaluated", "No bound packet")
    try:
        return _verified_packet_state(out, packet, index, checks)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return PacketState(packet, "fail", "not-evaluated", f"{type(exc).__name__}: {exc}")


def _verified_packet_state(
    out: Path, packet: str, index: dict[str, object], checks: dict[str, dict[str, object]]
) -> PacketState:
    folder = out / packet
    digest = _digest(folder / "packet.json")
    if _mapping(index["packet_manifests"]).get(packet) != digest:
        msg = "Packet manifest is absent from or differs from test-set snapshot"
        raise ValueError(msg)
    _integrity(folder)
    result = checks.get(packet, {})
    client = "not-evaluated"
    if result.get("packet_manifest_sha256") == digest:
        client = "pass" if result.get("status") == "succeeded" else "fail"
    return PacketState(packet, "pass", client, "")


def audit(out: Path) -> dict:
    contract = load_contract()
    index = verified_index(out)
    checks = _client_results(out)
    states = {packet: _packet_state(out, packet, index, checks) for packet in sorted(contract.packet_ids)}
    rows = [_audit_requirement(requirement, contract, states) for requirement in contract.requirements]
    return {
        "schema_version": 1,
        "scope_id": contract.scope_id,
        "suite_kind": index["suite_kind"],
        "qualification_complete": all(row["qualified"] for row in rows),
        "optional_packet_ids": sorted(set(_mapping(index["packet_manifests"])) - contract.packet_ids),
        "qualification_note": "Native and scientific evidence are not certified by this readiness audit.",
        "summary": {
            "requirements": len(rows),
            "availability": dict(sorted(Counter(r["availability"] for r in rows).items())),
            "readiness": dict(sorted(Counter(r["readiness"] for r in rows).items())),
        },
        "requirements": rows,
        "packets": [asdict(state) for state in states.values()],
    }


def _audit_requirement(requirement: Requirement, contract: Contract, states: dict[str, PacketState]) -> dict:
    candidates = [states[packet] for packet in requirement.packet_ids]
    available = [p for p in candidates if p.integrity != "missing"]
    dimensions = dict.fromkeys(contract.dimensions, "not-evaluated")
    if available:
        dimensions["input-integrity"] = "pass" if all(p.integrity == "pass" for p in available) else "fail"
        if any(p.client == "pass" for p in available):
            dimensions["client-readiness"] = "pass"
        elif any(p.client == "fail" for p in available):
            dimensions["client-readiness"] = "fail"
    readiness = "blocked" if requirement.blockers else "not-evaluated"
    if dimensions["input-integrity"] == "fail" or dimensions["client-readiness"] == "fail":
        readiness = "fail"
    elif not requirement.blockers and dimensions["client-readiness"] == "pass":
        readiness = "pass"
    return {
        **asdict(requirement),
        "availability": "present" if available else "missing",
        "readiness": readiness,
        "evidence": dimensions,
        "qualified": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("analysis/official-packets"))
    parser.add_argument("--output", type=Path, help="Explicit report destination; otherwise read-only stdout")
    parser.add_argument(
        "--require-ready", action="store_true", help="Fail when any requirement is missing, blocked or unchecked"
    )
    parser.add_argument(
        "--validate-contract", action="store_true", help="Validate the packaged catalog without a built corpus"
    )
    args = parser.parse_args()
    if args.validate_contract:
        contract = load_contract()
        print(f"Official scope {contract.scope_id}: {len(contract.requirements)} requirements")
        return 0
    report = audit(args.out.resolve())
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return int(
        args.require_ready
        and any(r["availability"] != "present" or r["readiness"] != "pass" for r in report["requirements"])
    )


if __name__ == "__main__":
    raise SystemExit(main())
