#!/usr/bin/env python3
"""Extract ZIP-format OIC exports, never execute contents. Destination must not exist."""
import argparse, pathlib, zipfile, stat, shutil, tempfile
MAX_FILES=10000; MAX_TOTAL=512*1024*1024; MAX_FILE=128*1024*1024

def extract(src,dest):
    dest=pathlib.Path(dest).absolute()
    if dest.exists() or dest.is_symlink(): raise ValueError('Destination must be new')
    if not dest.parent.is_dir() or dest.parent.resolve()!=dest.parent: raise ValueError('Use existing non-symlink parent')
    with zipfile.ZipFile(src) as z:
        infos=z.infolist(); seen=set(); total=0
        if len(infos)>MAX_FILES: raise ValueError('Too many entries')
        for i in infos:
            name=i.filename; parts=name.rstrip('/').split('/')
            if not name or '\\' in name or any(x in ('','.','..') or ':' in x or x.endswith((' ','.')) for x in parts) or name.startswith('/') or '\x00' in name: raise ValueError('Unsafe archive path')
            key='/'.join(parts).casefold()
            if key in seen: raise ValueError('Duplicate archive path')
            seen.add(key); typ=stat.S_IFMT(i.external_attr>>16)
            if typ not in (0,stat.S_IFREG,stat.S_IFDIR) or i.flag_bits&1: raise ValueError('Special/encrypted entry')
            total+=i.file_size
            if total>MAX_TOTAL or i.file_size>MAX_FILE or (i.file_size>1024*1024 and i.file_size/max(i.compress_size,1)>200): raise ValueError('Archive expansion limit')
        tmp=pathlib.Path(tempfile.mkdtemp(prefix='.extract-',dir=dest.parent))
        try:
            actual=0
            for i in infos:
                p=tmp.joinpath(*i.filename.rstrip('/').split('/'))
                if i.is_dir(): p.mkdir(parents=True,exist_ok=True); continue
                p.parent.mkdir(parents=True,exist_ok=True)
                with z.open(i) as inp,p.open('xb') as out:
                    size=0
                    while chunk:=inp.read(65536):
                        size+=len(chunk); actual+=len(chunk)
                        if size>MAX_FILE or actual>MAX_TOTAL: raise ValueError('Actual expansion limit')
                        out.write(chunk)
            if dest.exists(): raise ValueError('Destination exists')
            tmp.rename(dest)
        finally:
            if tmp.exists(): shutil.rmtree(tmp)
    return dest
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('archive'); p.add_argument('destination'); a=p.parse_args(); print(extract(a.archive,a.destination))
