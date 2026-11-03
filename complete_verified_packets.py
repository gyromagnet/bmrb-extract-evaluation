#!/usr/bin/env python3
"""Conservative packet completion: remove only independently evidenced blockers.

Reads built packet manifests. Never treats file count or index range as molecular
compatibility. Leaves A03/A04/A07 blocked without matching scientific evidence.
"""
import argparse
import json
from pathlib import Path

def run(repo: Path, suite: Path, built: Path, apply: bool):
    results = []
    for case in ("A02", "B03"):
        path = suite / "cases" / case / "packet.json"
        packet_path = built / case / "packet.json"
        if not path.is_file() or not packet_path.is_file():
            results.append({"case":case,"action":"skip","reason":"spec or built packet missing"})
            continue
        spec=json.loads(path.read_text())
        packet=json.loads(packet_path.read_text())
        coords=[f for f in packet.get("files",[]) if f.get("upload_code")=="co-pdb"]
        verified= len(coords)==1 and coords[0].get("provenance")=="derived_gemmi_cif_to_pdb_identity_roundtrip"
        if verified:
            p=built/case/coords[0]["path"]
            verified=p.is_file() and p.suffix.lower()==".pdb"
        if not verified:
            results.append({"case":case,"action":"blocked","reason":"no verified CIF→PDB roundtrip evidence"})
            continue
        old=spec.get("blockers",[])
        new=[b for b in old if "Verified PDB" not in b and "CIF cannot be relabeled PDB" not in b]
        if len(new)==len(old):
            results.append({"case":case,"action":"unchanged","remaining_blockers":new})
            continue
        if apply:
            spec["blockers"]=new
            spec.setdefault("validation",{})["coordinate_format"]="gemmi_identity_roundtrip"
            path.write_text(json.dumps(spec,indent=2)+"\n")
        results.append({"case":case,"action":"updated" if apply else "would_update","remaining_blockers":new})
    for case in ("A03","A04","A07"):
        results.append({"case":case,"action":"blocked",
                        "reason":{"A03":"coordinate/accession/restraint correspondence unverified",
                                  "A04":"XEASY assignment/peak/coordinate correspondence unverified",
                                  "A07":"AMBER topology/coordinate/restraint correspondence unverified"}[case]})
    return results

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--repo",type=Path,required=True)
    ap.add_argument("--suite",type=Path,default=Path("p0_suite"))
    ap.add_argument("--built",type=Path,default=Path("analysis/p0-packets-v4"))
    ap.add_argument("--apply",action="store_true")
    args=ap.parse_args()
    root=args.repo.resolve()
    suite=args.suite if args.suite.is_absolute() else root/args.suite
    built=args.built if args.built.is_absolute() else root/args.built
    print(json.dumps(run(root,suite,built,args.apply),indent=2))
