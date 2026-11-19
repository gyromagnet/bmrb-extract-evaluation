"""Print a command for a ready case. This script never executes the command."""

import argparse
import hashlib
import json
import shlex
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PURPOSES = {
    "co": "coordinates",
    "nm-shi": "chemical_shifts",
    "nm-res": "restraints",
    "nm-pea": "peaks",
    "nm-aux": "topology",
    "nm-uni-str": "nmr_star",
    "nm-uni-nef": "nef",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case")
    parser.add_argument("--instance", choices=["pdbj_hosted", "bmrb_production"])
    parser.add_argument("--out", type=Path, help="Required with --instance")
    args = parser.parse_args()
    if Path(args.case).name != args.case or args.case in {".", ".."}:
        parser.error("Invalid case ID")
    case = ROOT / "cases" / args.case
    if not (case / "submission.json").exists():
        parser.error("Unknown case")
    plan = json.loads((case / "submission.json").read_text())
    if plan["readiness"] != "ready":
        parser.error("Case has an unresolved pre-submission limitation")
    if bool(args.instance) != bool(args.out):
        parser.error("--instance and --out must be supplied together")
    command = ["uv", "run", "bmrb-evaluate", "--target", plan["target"]]
    for item in plan["upload_plan"]:
        code = item["selector"]
        purpose = next(value for prefix, value in PURPOSES.items() if code.startswith(prefix))
        path = case / item["path"]
        if path.resolve().parent != case / "inputs" or not path.is_file() or path.is_symlink():
            parser.error(f"Missing or unsafe staged file {item['path']}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            parser.error(f"Input hash drift for {item['path']}")
        command.extend(["--file", f"{purpose}:{code}={path}"])
    if args.instance:
        command = [
            "BMRB_EXTRACT_ALLOW_REMOTE=1",
            *command,
            "--remote",
            "--instances",
            args.instance,
            "--out",
            str(args.out.absolute()),
            "--progress-json",
        ]
    else:
        command.append("--dry-run")
    print(shlex.join(command))


if __name__ == "__main__":
    main()
