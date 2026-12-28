#!/usr/bin/env python3
import argparse, re, pathlib, os

def safe_id(value):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,119}', value) or value.endswith('.') or value.upper().split('.')[0] in {'CON','PRN','AUX','NUL',*(f'COM{i}' for i in range(1,10)),*(f'LPT{i}' for i in range(1,10))}:
        raise ValueError('Use a safe inventory ID or integration code')
    return value

def create(root, ident):
    root=pathlib.Path(root).resolve(strict=True); ident=safe_id(ident)
    base=root/'integration-reviews'; dest=base/ident
    for p in [base,base/'_shared',base/'_shared'/'01-design',dest,*[dest/x for x in ('01-design','02-source-code','03-runtime-evidence','04-testing','05-analysis','06-reports','07-proposed-fixes')]]:
        if p.is_symlink(): raise ValueError('Symlink rejected')
        p.mkdir(mode=0o700,exist_ok=True)
    manifest=dest/'integration-manifest.md'
    if manifest.is_symlink(): raise ValueError('Symlink rejected')
    if not manifest.exists():
        with manifest.open('x',encoding='utf-8') as f:
            f.write(f'# Integration manifest: {ident}\n\n- OIC code / project: TBD\n- Environment / deployed version: TBD\n- Business process / owner / criticality: TBD\n- Source / target / pattern: TBD\n- Artifact inventory and hashes: TBD\n- Dependencies: TBD\n- Missing evidence: TBD\n- Assessment history: TBD\n')
    return dest
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('root'); p.add_argument('id'); a=p.parse_args(); print(create(a.root,a.id))
