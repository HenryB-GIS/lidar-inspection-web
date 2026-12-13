"""Inspect LAS/LAZ headers only; does not validate or decompress point records.

AI-assisted portfolio audit, December 2026. Requires laspy 2.5.4.
"""
import argparse
import hashlib
import json
from pathlib import Path
import laspy


FILES=['Assignment 2/2219.las','Assignment 2/Hamilton.las','Assignment 2/Mexico.las','Assignment 5/Gisborne.laz']


def inspect(root):
    result=[]
    for relative in FILES:
        path=root/relative
        with laspy.open(path) as reader:
            h=reader.header
            try:
                crs=h.parse_crs()
                crs_label=crs.to_string() if crs else None
            except Exception as exc:
                crs_label='Unparsed: '+type(exc).__name__
            result.append({'file':relative,'bytes':path.stat().st_size,
                'las_version':str(h.version),'point_format':h.point_format.id,
                'header_point_count':h.point_count,'dimensions':list(h.point_format.dimension_names),
                'scales':h.scales.tolist(),'offsets':h.offsets.tolist(),
                'bounds_min':h.mins.tolist(),'bounds_max':h.maxs.tolist(),'crs':crs_label,
                'sha256':None})
        with path.open('rb') as source:
            result[-1]['sha256']=hashlib.file_digest(source,'sha256').hexdigest()
    return {'audit_date':'2026-12-09','method':'Header inspection only; no record-level verification or viewer rebuild',
            'laspy_version':laspy.__version__,'files':result}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive',type=Path,required=True)
    p.add_argument('--output',type=Path,default=Path(__file__).resolve().parents[1]/'evidence/header_audit.json')
    a=p.parse_args(); result=inspect(a.archive)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(result,indent=2))
