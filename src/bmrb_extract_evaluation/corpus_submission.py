"""Explicit, reproducible input bundles shared by local and hosted evidence runners."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path

PURPOSE_CODES = {
    "chemical_shifts": "nm-shi",
    "coordinates": "co-cif",
    "peaks": "nm-pea-any",
    "restraints": "nm-res-oth",
    "topology": None,  # Source-specific code is required; no universal topology type.
    "nmr_star": "nm-uni-str",
    "nef": "nm-uni-nef",
}
ALIASES = {
    "chemical-shifts": "chemical_shifts",
    "chemical_shift_assignments": "chemical_shifts",
    "chemical-shift-assignments": "chemical_shifts",
    "model": "coordinates",
}
TARGETS = {"bmrbdep", "onedep", "repl_cs"}
UPLOAD_PREFIXES = {
    "chemical_shifts": ("nm-shi",),
    "coordinates": ("co-cif", "co-pdb"),
    "peaks": ("nm-pea-",),
    "restraints": ("nm-res-",),
    "topology": ("nm-aux-",),
    "nmr_star": ("nm-uni-str",),
    "nef": ("nm-uni-nef",),
}


@dataclass(frozen=True)
class InputFile:
    purpose: str
    path: Path
    file_type: str

    def record(self) -> dict:
        payload = self.path.read_bytes()
        return {
            "purpose": self.purpose,
            "name": self.path.name,
            "file_type": self.file_type,
            "sha256": hashlib.sha256(payload).hexdigest(),
            "size": len(payload),
            "role": self.purpose,
        }


@dataclass(frozen=True)
class Submission:
    target: str
    files: tuple[InputFile, ...]

    def __post_init__(self) -> None:
        """Reject unsupported combinations before any submission or conversion."""
        if self.target not in TARGETS:
            msg = f"Unsupported target: {self.target}"
            raise ValueError(msg)
        if not self.files:
            msg = "At least one --file is required"
            raise ValueError(msg)
        _validate_file_types(self.files)
        purposes = {item.purpose for item in self.files}
        if "peaks" in purposes and "chemical_shifts" not in purposes:
            msg = "Peak submissions require an explicitly supplied chemical_shifts file"
            raise ValueError(msg)
        validators = {
            "bmrbdep": _validate_bmrbdep,
            "onedep": _validate_onedep,
            "repl_cs": _validate_repl_cs,
        }
        validators[self.target](self.files, purposes)

    def record(self) -> dict:
        return {"target_depsys": self.target, "files": [item.record() for item in self.files]}


def _validate_file_types(files: tuple[InputFile, ...]) -> None:
    if sum(item.purpose == "coordinates" for item in files) > 1:
        msg = "Only one coordinate model can be supplied"
        raise ValueError(msg)
    for item in files:
        if not item.file_type.startswith(UPLOAD_PREFIXES[item.purpose]):
            msg = f"{item.purpose} cannot use upload type {item.file_type}"
            raise ValueError(msg)
        if item.path.suffix.lower() == ".nef" and item.purpose != "nef":
            msg = "NEF input must use --file nef=PATH"
            raise ValueError(msg)
        if item.path.suffix.lower() == ".pdb" and item.purpose == "coordinates" and item.file_type != "co-pdb":
            msg = "PDB coordinates require --file coordinates:co-pdb=PATH"
            raise ValueError(msg)


def _validate_bmrbdep(_files: tuple[InputFile, ...], purposes: set[str]) -> None:
    if "coordinates" in purposes:
        msg = "bmrbdep does not accept coordinate model inputs"
        raise ValueError(msg)
    if purposes & {"peaks", "restraints"}:
        msg = "bmrbdep does not process peak or restraint files; use onedep"
        raise ValueError(msg)
    if not purposes & {"chemical_shifts", "nmr_star", "nef"}:
        msg = "bmrbdep requires an assigned chemical shift or unified NMR file"
        raise ValueError(msg)


def _validate_onedep(_files: tuple[InputFile, ...], purposes: set[str]) -> None:
    if "coordinates" not in purposes:
        msg = "onedep requires an explicitly supplied coordinates file"
        raise ValueError(msg)
    separate = {"chemical_shifts", "peaks", "restraints", "topology"}
    if purposes & {"nef", "nmr_star"} and purposes & separate:
        msg = "onedep unified NEF/NMR-STAR cannot be combined with separate NMR inputs"
        raise ValueError(msg)
    if "nef" in purposes and "nmr_star" in purposes:
        msg = "Provide exactly one unified NEF or NMR-STAR input for onedep"
        raise ValueError(msg)


def _validate_repl_cs(files: tuple[InputFile, ...], purposes: set[str]) -> None:
    if purposes != {"coordinates", "nmr_star", "chemical_shifts"}:
        msg = "repl_cs requires coordinates, nmr_star and chemical_shifts only"
        raise ValueError(msg)
    if len(files) != len(purposes):
        msg = "repl_cs requires exactly one file for each purpose"
        raise ValueError(msg)


def parse_files(specs: list[str], target: str) -> Submission:
    """Parse --file PURPOSE=PATH or PURPOSE:UPLOAD_CODE=PATH; never add inputs."""
    files = []
    for spec in specs:
        if "=" not in spec:
            msg = f"Expected --file PURPOSE=PATH: {spec}"
            raise ValueError(msg)
        label, filename = spec.split("=", 1)
        purpose, separator, code = label.partition(":")
        purpose = ALIASES.get(purpose, purpose)
        if purpose not in PURPOSE_CODES:
            msg = f"Unknown file purpose: {purpose}"
            raise ValueError(msg)
        if not filename:
            msg = "Empty input path"
            raise ValueError(msg)
        path = Path(filename).expanduser().resolve()
        if not path.is_file():
            raise FileNotFoundError(path)
        file_type = code if separator else PURPOSE_CODES[purpose]
        if not file_type:
            msg = f"{purpose} requires a specific :UPLOAD_CODE"
            raise ValueError(msg)
        files.append(InputFile(purpose, path, file_type))
    return Submission(target, tuple(files))
