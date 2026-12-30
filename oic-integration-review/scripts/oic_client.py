#!/usr/bin/env python3
"""Bounded, named OIC retrieval operations. Standard library only."""
import argparse, base64, hashlib, json, os, pathlib, re, sys, urllib.request, urllib.parse, urllib.error, zipfile, io, datetime
PREFIX='/ic/api/integration/v1/'
MAX=128*1024*1024
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**k): return None

def https_url(value, base=False):
    u=urllib.parse.urlsplit(value)
    if u.scheme!='https' or not u.hostname or u.username or u.password or u.query or u.fragment or (base and u.path not in ('','/')): raise ValueError('Expected approved HTTPS URL without credentials/query')
    return value.rstrip('/')

def ident(v):
    if not v or not re.fullmatch(r'[A-Za-z0-9_.$@| -]{1,200}',v): raise ValueError('Invalid identifier')
    return urllib.parse.quote(v,safe='')

def filter_value(v):
    if not re.fullmatch(r'[A-Za-z0-9_.-]{1,150}',v or ''): raise ValueError('Invalid filter identifier')
    return v

class CredentialError(ValueError):
    """Safe diagnostic: never include credential contents."""


def resolve_credentials(cfg, config_path=None):
    names = [cfg['client_id_env'], cfg['client_secret_env']]
    if any(not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', n) for n in names):
        raise CredentialError('Invalid credential variable mapping')
    if config_path is not None:
        config = pathlib.Path(config_path).absolute()
        if config.is_symlink() or config.parent.resolve() != config.parent:
            raise CredentialError('Use a non-symlink project configuration path')
        env_path = config.parent / '.env'
        if env_path.is_symlink():
            raise CredentialError('Project .env must not be a symbolic link')
        if env_path.exists():
            if not env_path.is_file():
                raise CredentialError('Project .env must be a regular file')
            values = {}
            try:
                with env_path.open(encoding='utf-8-sig') as f:
                    text = f.read(65537)
                if len(text) > 65536:
                    raise CredentialError('Project .env exceeds size limit')
                for line in text.splitlines():
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    match = re.fullmatch(r'([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)', line)
                    if not match:
                        raise CredentialError('Invalid project .env assignment')
                    name, value = match.groups()
                    if name in values:
                        raise CredentialError('Duplicate project .env variable')
                    if value.startswith(('"', "'")):
                        if len(value) < 2 or value[-1] != value[0]:
                            raise CredentialError('Unclosed project .env quote')
                        value = value[1:-1]
                    values[name] = value
            except (OSError, UnicodeError):
                raise CredentialError('Cannot read project .env') from None
            if any(not values.get(n) for n in names):
                raise CredentialError('Selected environment credentials missing in project .env; OS fallback disabled')
            return tuple(values[n] for n in names)
    values = tuple(os.environ.get(n) for n in names)
    if not all(values):
        raise CredentialError('Required credential environment variables are missing')
    return values


class Client:
    def __init__(self,cfg,config_path=None):
        self.config_path=config_path
        self.cfg=cfg; self.base=https_url(cfg['base_url'],True); self.token_url=https_url(cfg['token_url']); self.generation=int(cfg['generation'])
        if self.generation not in (2,3): raise ValueError('Unsupported generation')
        self.opener=urllib.request.build_opener(NoRedirect()); self.token=None
    def request(self,url,method,headers,data=None,max_size=MAX):
        try:
            with self.opener.open(urllib.request.Request(url,data=data,headers=headers,method=method),timeout=60) as r:
                out=r.read(max_size+1)
                if len(out)>max_size: raise ValueError('Response size limit exceeded')
                return out
        except urllib.error.HTTPError as e: raise RuntimeError(f'HTTP {e.code}; check role, endpoint, generation and scope') from None
        except urllib.error.URLError: raise RuntimeError('Network/TLS error; check approved endpoint') from None
    def authenticate(self):
        if self.token: return
        cid, secret = resolve_credentials(self.cfg, self.config_path)
        auth=base64.b64encode((urllib.parse.quote_plus(cid)+':'+urllib.parse.quote_plus(secret)).encode()).decode()
        data=urllib.parse.urlencode({'grant_type':'client_credentials','scope':self.cfg['scope']}).encode()
        raw=self.request(self.token_url,'POST',{'Authorization':'Basic '+auth,'Content-Type':'application/x-www-form-urlencoded','Accept':'application/json'},data,1024*1024)
        self.token=json.loads(raw)['access_token']
    def retrieve(self,op,*,id=None,project=None,limit=50,offset=0,code=None,version=None,status='FAILED',window='1d',approved=False):
        if not 1<=limit<=100 or not 0<=offset<=10000: raise ValueError('Pagination bounds')
        q={}; method='GET'; body=None; binary=False
        if self.generation==3: q['integrationInstance']=self.cfg['instance_name']
        if op in ('validate','list','projects','project-integrations','connections','lookups','libraries'):
            if op in ('projects','project-integrations') and self.generation!=3: raise ValueError('Project API requires Gen 3')
            route={'validate':'integrations','list':'integrations','projects':'projects','connections':'connections','lookups':'lookups','libraries':'libraries'}.get(op)
            if op=='project-integrations': route='projects/'+ident(project)+'/integrations'
            q.update(limit=1 if op=='validate' else limit,offset=offset)
        elif op=='metadata': route='integrations/'+ident(id)
        elif op=='export-iar': route='integrations/'+ident(id)+'/archive'; binary=True; q['includeRecordingFlag']='false'
        elif op=='export-par': route='packages/'+ident(id)+'/archive'; binary=True; q['includeRecordingFlag']='false'
        elif op=='export-car':
            if self.generation!=3 or not approved: raise ValueError('Gen 3 and explicit project-export approval required')
            route='projects/'+ident(id)+'/archive'; binary=True; method='POST'; body=b'{}'
        elif op=='instances':
            if window not in ('1h','6h','1d','2d','3d'): raise ValueError('Select bounded documented window')
            if status not in ('FAILED','COMPLETED','ABORTED'): raise ValueError('Invalid status')
            f=[f"timewindow:'{window}'",f"code:'{filter_value(code)}'",f"version:'{filter_value(version)}'",f"status:'{status}'"]
            if project:
                if self.generation!=3: raise ValueError('Project filter requires Gen 3')
                f.append(f"projectCode:'{filter_value(project)}'")
            q.update(q='{'+','.join(f)+'}',limit=limit,offset=offset)
            if self.generation==3: q['return']='metadataminimal'
            route='monitoring/instances'
        elif op=='stream':
            if not approved or self.cfg.get('allow_sensitive_streams') is not True: raise ValueError('Stream needs config opt-in and explicit scoped approval')
            route='monitoring/instances/'+ident(id)+('/activityStreamDetails' if self.generation==3 else '/activityStream')
        else: raise ValueError('Operation not allowlisted')
        self.authenticate(); headers={'Authorization':'Bearer '+self.token,'Accept':'application/octet-stream' if binary else 'application/json'}
        if body is not None: headers['Content-Type']='application/json'
        raw=self.request(self.base+PREFIX+route+'?'+urllib.parse.urlencode(q),method,headers,body)
        if binary:
            if not zipfile.is_zipfile(io.BytesIO(raw)): raise ValueError('Response is not a ZIP archive')
        else:
            json.loads(raw)
        return raw

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--config',required=True); p.add_argument('--env',required=True); p.add_argument('operation',choices=['validate','list','projects','project-integrations','metadata','connections','lookups','libraries','export-iar','export-par','export-car','instances','stream']); p.add_argument('--id'); p.add_argument('--project'); p.add_argument('--code'); p.add_argument('--version'); p.add_argument('--status',default='FAILED'); p.add_argument('--window',default='1d'); p.add_argument('--limit',type=int,default=50); p.add_argument('--offset',type=int,default=0); p.add_argument('--approved',action='store_true',help='Only after explicit human approval of this exact scope'); p.add_argument('--out',required=True,help='New local evidence path; never stdout'); a=p.parse_args()
    try:
        cfg=json.loads(pathlib.Path(a.config).read_text())['environments'][a.env]
        out=pathlib.Path(a.out).absolute(); meta=out.with_name(out.name+'.provenance.json')
        if not out.parent.is_dir() or out.parent.resolve()!=out.parent or out.exists() or out.is_symlink() or meta.exists() or meta.is_symlink(): raise ValueError('Use new file in existing non-symlink evidence directory')
        raw=Client(cfg,a.config).retrieve(a.operation,id=a.id,project=a.project,code=a.code,version=a.version,status=a.status,window=a.window,limit=a.limit,offset=a.offset,approved=a.approved)
        def write_private(path,data):
            fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            with os.fdopen(fd,'wb') as f: f.write(data)
        write_private(out,raw)
        m={'environment':a.env,'generation':cfg['generation'],'operation':a.operation,'id':a.id,'project':a.project,'code':a.code,'version':a.version,'status':a.status,'window':a.window,'limit':a.limit,'offset':a.offset,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'approval_flag':a.approved,'classification':'unreviewed customer evidence; do not read into AI before screening'}
        write_private(meta,json.dumps(m,indent=2).encode()); print('Saved evidence and provenance; screen before model access.')
    except CredentialError as e:
        print(str(e),file=sys.stderr); return 1
    except (ValueError,KeyError,RuntimeError,OSError,TypeError):
        # Never print arbitrary exception contents or HTTP bodies (may contain secrets).
        print('Retrieval failed; verify config, credentials, endpoint permissions, output path and response format. Do not bypass controls.',file=sys.stderr); return 1
    return 0
if __name__=='__main__': sys.exit(main())
