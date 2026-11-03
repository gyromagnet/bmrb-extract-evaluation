#!/usr/bin/env python3
"""Rebuild manifest-only case specifications from the supplied original manifest export."""
import json,re,pathlib
root=pathlib.Path(__file__).parent
source=root/'original_manifests.txt'
text=source.read_text()
all_specs={}
for m in re.finditer(r'<file:content name="([^"]+/packet.json)"[^>]*>\n(.*?)\n</file:content>',text,re.S):
    try: all_specs[m.group(1)]=json.loads(m.group(2))
    except json.JSONDecodeError: pass
base='analysis/official-packets-xeasy-fixed-v2/'
# Each tuple: source packet, selected source codes (or (code,name)), override code, override name.
def sel(packet,code,name=None,override=None,rename=None): return (packet,code,name,override,rename)
C='cross-cyana--sparky'; X='cross-cyana--xeasy'; N='cross-cns--sparky'; A='cross-amber--nmrview'; R='cross-xplor-nih--aria'; U='unified-nef11-onedep'; S='bmrbdep-nmrstar-shifts'; F='bmrbdep-nef11'
plans={
'A01':('onedep','separated',[sel(C,'co-cif'),sel(C,'nm-shi'),sel(C,'nm-res-cya')],[]),
'A02':('onedep','separated',[sel(N,'co-cif',override='co-pdb',rename='reference_model.pdb'),sel(N,'nm-shi'),sel(N,'nm-res-cns')],['Verified PDB coordinate counterpart required; CIF cannot be relabeled PDB']),
'A03':('onedep','accession',[sel(R,'co-cif'),sel(R,'nm-res-xpl')],['Select and verify a matching real BMRB accession; no shifts file uploaded']),
'A04':('onedep','separated',[sel(X,'co-cif'),sel(X,'nm-shi'),sel(X,'nm-res-cya'),sel(X,'nm-pea-any',override='nm-pea-xea'),],['XEASY .prot dependency must be supplied and atom assignments checked']),
'A05':('onedep','separated',[sel(N,'co-cif'),sel(N,'nm-shi'),sel(N,'nm-res-cns'),sel(N,'nm-pea-any',override='nm-pea-spa')],[]),
'A06':('onedep','separated',[sel(R,'co-cif'),sel(R,'nm-shi'),sel(R,'nm-res-xpl'),sel(R,'nm-pea-any',override='nm-pea-ari')],[]),
'A07':('onedep','separated',[sel(A,'co-cif'),sel(A,'nm-shi'),sel(A,'nm-res-amb'),sel(A,'nm-pea-any',override='nm-pea-vie')],['AMBER topology required and must map restraint indices to coordinate atoms']),
'B01':('onedep','combined',[sel(U,'co-cif'),sel(U,'nm-uni-nef')],['Verify NEF contains required shifts and restraints']),
'B02':('onedep','combined',[sel(U,'co-cif')],['Provide real unified NMR-STAR with matched coordinates, shifts, and restraints']),
'B03':('onedep','combined',[sel(U,'co-cif',override='co-pdb',rename='two_residue_model.pdb'),sel(U,'nm-uni-nef')],['Verified PDB counterpart required; CIF cannot be relabeled PDB','Verify NEF contains required shifts and restraints']),
'C01':('onedep','replacement',[sel(U,'co-cif'),sel(S,'nm-shi')],['Provide unified NMR-STAR containing original shifts and matching reference','Provide distinct replacement shift values and test replacement semantics']),
'D01':('bmrbdep','shifts',[sel(S,'nm-shi')],[]),
'D02':('bmrbdep','shifts',[],['Provide real XEASY chemical-shift .prot fixture and explicit nm-shi-xea reader']),
'D03':('bmrbdep','unified',[sel(F,'nm-uni-nef')],[]),
'D04':('bmrbdep','unified',[],['Provide real unified NMR-STAR fixture (nm-uni-str)']),
}
for ident,(target,workflow,items,blockers) in plans.items():
    files=[]
    for packet,code,name,override,rename in items:
        path=base+packet+'/packet.json'; source=all_specs[path]
        matches=[f for f in source['files'] if f['upload_code']==code and (name is None or f['name']==name)]
        assert len(matches)==1,(ident,packet,code)
        f=matches[0]
        # Do not misrepresent the original bytes as a different format.
        if rename:
            files.append({'name':rename,'upload_code':override,'source_packet':base+packet,'source_name':f['name'],'source_upload_code':code,'requires_conversion':True})
        else:
            files.append({'name':f['name'],'upload_code':override or code,'source_packet':base+packet,'source_name':f['name'],'source_upload_code':code,'original_sha256':f['sha256'],'evidence_class':source.get('evidence_class')})
    spec={'schema_version':2,'p0_case':ident,'target_depsys':target,'workflow':workflow,'files':files,'blockers':blockers,'validation':{'manifest':'planned','source_hashes':'not_checked','cross_file_semantics':'not_checked','server':'not_attempted'},'notes':'Manifest-only plan. Native source files not included in this archive.'}
    folder=root/'cases'/ident;folder.mkdir(parents=True,exist_ok=True)
    (folder/'packet.json').write_text(json.dumps(spec,indent=2)+'\n')
print('Generated',len(plans),'case specifications')
