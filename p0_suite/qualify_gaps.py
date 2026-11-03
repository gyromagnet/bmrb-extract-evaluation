#!/usr/bin/env python3
"""Read-only P0 gap qualification. No directory proximity is treated as compatibility."""
import argparse, hashlib, json, re
from pathlib import Path

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def record(p, repo): return {'path':str(p.relative_to(repo)), 'sha256':digest(p), 'bytes':p.stat().st_size}
def prot_rows(p):
    rows=[]; malformed=[]
    for i,line in enumerate(p.read_text(errors='replace').splitlines(),1):
        s=line.strip()
        if not s or s.startswith(('#',';')): continue
        parts=s.split()
        # XEASY chemical shifts: index shift error atom residue_number [optional residue]
        if len(parts)>=5 and parts[0].isdigit():
            try:
                idx=int(parts[0]); shift=float(parts[1]); error=float(parts[2]); atom=parts[3]; residue=int(parts[4]);
                if not (-1000 < shift < 10000 and error>=0): raise ValueError()
                rows.append({'index':idx,'shift':shift,'error':error,'atom':atom,'residue':residue})
            except ValueError: malformed.append(i)
        elif re.match(r'^\d+\s',s): malformed.append(i)
    ids=[r['index'] for r in rows]
    return {'rows':len(rows),'unique_indices':len(set(ids)),'duplicate_indices':sorted(k for k in set(ids) if ids.count(k)>1)[:20], 'malformed_numbered_lines':malformed[:20], 'sample':rows[:3], 'indices':set(ids)}
def peak_refs(p):
    refs=set(); n=0; examples=[]
    for line in p.read_text(errors='replace').splitlines():
        s=line.strip()
        if not s or s.startswith(('#',';')):continue
        fields=s.split()
        # XEASY .peaks: leading peak ID, then dimension chemical shifts, color/type and assignment IDs.
        # Dimension count is format-specific; do not infer indices from arbitrary numeric tokens.
        if fields[0].isdigit():
            n+=1
            if len(examples)<3: examples.append(s[:200])
    return {'numbered_peak_lines':n,'examples':examples,'assignment_indices':None,'limitation':'Peak dimension/assignment schema not established; index matching deliberately not asserted'}
def prmtop(p):
    text=p.read_text(errors='replace'); blocks={}
    for match in re.finditer(r'(?m)^%FLAG\s+(\S+)\s*$',text):
        start=match.end(); following=re.search(r'(?m)^%FLAG\s+',text[start:]); end=start+following.start() if following else len(text)
        body=text[start:end]; lines=[x for x in body.splitlines() if x.strip() and not x.startswith('%')]
        blocks[match.group(1)]=lines
    pointers=blocks.get('POINTERS',[])
    nums=[int(v) for line in pointers for v in re.findall(r'[-+]?\d+',line)]
    fmt=re.search(r'(?m)^%FLAG ATOM_NAME\s*\n%FORMAT\([^\n]*[aA](\d+)\)',text)
    width=int(fmt.group(1)) if fmt else None
    atom_names=[line[i:i+width].strip() for line in blocks.get('ATOM_NAME',[]) for i in range(0,len(line),width)] if width else []
    natom=nums[0] if nums else None
    return {'natom':natom,'atom_names_count':len(atom_names),'atom_names_sample':atom_names[:12], 'residue_labels_present':'RESIDUE_LABEL' in blocks, 'atom_count_consistent':natom is not None and len(atom_names)==natom}
def rst_refs(p):
    text=p.read_text(errors='replace')
    # Amber NMR &rst: iat= atom indices, with 0/-1 often denoting group syntax.
    refs=[]
    for m in re.finditer(r'(?is)\biat\s*=\s*([^/]*?)(?=\b(?:r1|r2|r3|r4|rk2|rk3|igr1|igr2|iresid|ifvari|nstep1|nstep2|ninc|ialtd|rstwt)\s*=|/|&end|$)',text):
        refs += [int(x) for x in re.findall(r'[-+]?\d+',m.group(1))]
    return {'iat_references':len(refs),'max_positive_index':max((i for i in refs if i>0),default=None),'nonpositive':sum(i<=0 for i in refs),'indices_sample':refs[:16]}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--repo',type=Path,default=Path('.'));ap.add_argument('--out',type=Path,default=Path('analysis/p0-gap-qualification.json'));a=ap.parse_args();repo=a.repo.resolve()
    results={'schema_version':1,'qualification':'candidate screening only; no packet is scientifically complete by this report','cases':{}}
    protdir=repo/'test_files'; prots=sorted(protdir.rglob('*.prot')) if protdir.exists() else []
    protdata=[]
    for p in prots:
        d=prot_rows(p); indices=d.pop('indices'); protdata.append((p,indices,d))
    d02=[{**record(p,repo),**d,'candidate_valid':d['rows']>0 and d['rows']==d['unique_indices'] and not d['malformed_numbered_lines']} for p,_,d in protdata]
    results['cases']['D02']={'candidates':d02,'status':'candidates_only','note':'Reader upload-code acceptance not verified'}
    peak=repo/'test_files/synthetic/positive/peaks/xeasy/noesy.peaks'
    results['cases']['A04']={'peak':{**record(peak,repo),**peak_refs(peak)} if peak.exists() else None,'prot_candidates':[{**record(p,repo),**d} for p,_,d in protdata], 'status':'assignment_compatibility_unverified'}
    topologies=sorted(protdir.rglob('*.prmtop')) if protdir.exists() else []
    rst=repo/'test_files/synthetic/positive/restraints/amber/distance.rst'
    rst_info={**record(rst,repo),**rst_refs(rst)} if rst.exists() else None
    results['cases']['A07']={'topologies':[{**record(p,repo),**prmtop(p)} for p in topologies], 'restraint':rst_info,'status':'topology_coordinate_compatibility_unverified'}
    for key,pdb,bmrb in [('2l9r','2l9r.cif','bmr17484_3.str'),('2mtx','2MTX.cif','bmr25190_3.str')]:
        folder=repo/'test_files/matched'/key
        results['cases'].setdefault('A03',{'matched_pairs':[],'status':'restraint_compatibility_unverified'})['matched_pairs'].append({'pdb_id':key.upper(),'coordinate':record(folder/pdb,repo) if (folder/pdb).exists() else None,'star':record(folder/bmrb,repo) if (folder/bmrb).exists() else None})
    out=(repo/a.out).resolve();out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(results,indent=2)+'\n')
    for case,info in results['cases'].items():
        print(f'{case}: {info["status"]}')
        if case=='D02':
            for d in info['candidates']:print('  ',d['path'],'rows=',d['rows'],'valid=',d['candidate_valid'])
        if case=='A07':
            for d in info['topologies']:print('  ',d['path'],'natom=',d['natom'],'consistent=',d['atom_count_consistent'])
            print('  restraint:',rst_info)
    print('Report:',out)
if __name__=='__main__':main()
