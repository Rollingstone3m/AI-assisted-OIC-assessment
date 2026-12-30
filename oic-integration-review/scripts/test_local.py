import unittest, tempfile, pathlib, zipfile, json
from workspace import create
from extract_archives import extract
from oic_client import Client, resolve_credentials, CredentialError
from unittest.mock import patch
import os, base64, urllib.parse
class Tests(unittest.TestCase):
    def test_workspace(self):
        with tempfile.TemporaryDirectory() as t:
            p=create(t,'INT-001'); self.assertTrue((p/'01-design').is_dir()); m=p/'integration-manifest.md'; m.write_text('preserve'); create(t,'INT-001'); self.assertEqual(m.read_text(),'preserve')
            with self.assertRaises(ValueError): create(t,'../bad')
    def test_solution_workspace(self):
        with tempfile.TemporaryDirectory() as t:
            root=pathlib.Path(t).resolve(); base=root/'integration-reviews'
            a=create(root,'IXM_IMPORT_LOCATIONS','HADIR')
            self.assertEqual(a,base/'HADIR'/'IXM_IMPORT_LOCATIONS')
            sm=a.parent/'solution-manifest.md'
            with sm.open('a') as f: f.write('Owner: preserve\n')
            (a/'01-design'/'FDD.txt').write_text('original')
            create(root,'IXM_IMPORT_LOCATIONS','HADIR')
            b=create(root,'IXM_IMPORT_EMPLOYEES','HADIR')
            self.assertTrue((a.parent/'_shared'/'01-design').is_dir())
            self.assertTrue((a.parent/'_solution-reports').is_dir())
            self.assertEqual(sm.read_text().count('[IXM_IMPORT_LOCATIONS]'),1)
            self.assertIn('[IXM_IMPORT_EMPLOYEES]',sm.read_text())
            self.assertIn('Owner: preserve',sm.read_text())
            self.assertEqual((a/'01-design'/'FDD.txt').read_text(),'original')
            self.assertTrue(b.is_dir())
            standalone=create(root,'LEGACY')
            for ident,solution in [('LEGACY','HADIR'),('A','LEGACY'),('HADIR',None),('A','../escape'),('A','hadir'),('A','A'),('IXM_IMPORT_LOCATIONS',None),('IXM_IMPORT_LOCATIONS','OTHER')]:
                with self.assertRaises(ValueError): create(root,ident,solution)
            self.assertTrue((standalone/'integration-manifest.md').is_file())
            self.assertFalse((a.parent/'LEGACY').exists())
            self.assertFalse((root/'escape').exists())
            outside=root/'outside'; outside.mkdir()
            (base/'LINK').symlink_to(outside, target_is_directory=True)
            with self.assertRaises(ValueError): create(root,'A','LINK')
            self.assertEqual(list(outside.iterdir()),[])
            (a.parent/'BAD').symlink_to(outside, target_is_directory=True)
            with self.assertRaises(ValueError): create(root,'BAD','HADIR')
            self.assertEqual(list(outside.iterdir()),[])

    def test_archives(self):
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t).resolve(); a=p/'a.iar'
            with zipfile.ZipFile(a,'w') as z: z.writestr('flow/map.xsl','example')
            self.assertEqual((extract(a,p/'out')/'flow/map.xsl').read_text(),'example')
            with zipfile.ZipFile(a,'w') as z: z.writestr('../escape','bad')
            with self.assertRaises(ValueError): extract(a,p/'bad')
            self.assertFalse((p/'bad').exists())
    def test_routing(self):
        c=Client({'base_url':'https://oic.example','token_url':'https://iam.example/token','generation':3,'instance_name':'test'}); c.token='mock'; calls=[]
        def request(url,method,headers,data=None,max_size=None): calls.append((url,method)); return b'{}'
        c.request=request
        c.retrieve('instances',code='AP',version='01.00.0000',status='FAILED'); self.assertIn('integrationInstance=test',calls[-1][0]); self.assertIn('code%3A%27AP%27',calls[-1][0]); self.assertEqual(calls[-1][1],'GET')
        for op in ['delete','stream','export-car']:
            with self.assertRaises(ValueError): c.retrieve(op,id='123')
        self.assertEqual(len(calls),1)
        with self.assertRaises(ValueError): c.retrieve('instances',code="AP',status:'COMPLETED",version='01.00.0000')
    def test_project_credentials(self):
        cfg={'client_id_env':'OIC_DEV_CLIENT_ID','client_secret_env':'OIC_DEV_CLIENT_SECRET'}
        with tempfile.TemporaryDirectory() as t, patch.dict(os.environ, {'OIC_DEV_CLIENT_ID':'os-id','OIC_DEV_CLIENT_SECRET':'os-secret'}):
            root=pathlib.Path(t).resolve()
            for name in ('a','b'): (root/name).mkdir()
            a=root/'a'/'oic-config.json'; b=root/'b'/'oic-config.json'
            a.write_text('{}'); b.write_text('{}')
            self.assertEqual(resolve_credentials(cfg,a),('os-id','os-secret'))
            for path,name in ((a,'a'),(b,'b')):
                path.with_name('.env').write_text(f'# comment\nOIC_DEV_CLIENT_ID={name}\nOIC_DEV_CLIENT_SECRET="{name}#$=literal"\n')
            self.assertEqual(resolve_credentials(cfg,a),('a','a#$=literal'))
            self.assertEqual(resolve_credentials(cfg,b),('b','b#$=literal'))
            self.assertEqual(os.environ['OIC_DEV_CLIENT_ID'],'os-id')
            for bad in ('OIC_DEV_CLIENT_ID=a', 'OIC_DEV_CLIENT_ID=a\nOIC_DEV_CLIENT_ID=b', 'export X=1', 'OIC_DEV_CLIENT_ID=a\nOIC_DEV_CLIENT_SECRET="bad'):
                a.with_name('.env').write_text(bad)
                with self.assertRaises(CredentialError): resolve_credentials(cfg,a)
            a.with_name('.env').unlink()
            if hasattr(os,'symlink'):
                try: a.with_name('.env').symlink_to(b.with_name('.env'))
                except OSError: pass
                else:
                    with self.assertRaises(CredentialError): resolve_credentials(cfg,a)
    def test_token_scope(self):
        cfg={'base_url':'https://oic.example','token_url':'https://iam.example/token','generation':3,'instance_name':'test','client_id_env':'ID','client_secret_env':'SECRET','scope':'https://resource.example:443/ic/api/'}
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t).resolve()/'oic-config.json'; p.write_text('{}'); p.with_name('.env').write_text('ID=pilot\nSECRET=abc#=$\n')
            c=Client(cfg,p)
            def request(url,method,headers,data=None,max_size=None):
                self.assertEqual(urllib.parse.parse_qs(data.decode())['scope'],[cfg['scope']])
                self.assertEqual(base64.b64decode(headers['Authorization'].split()[1]).decode(),'pilot:abc%23%3D%24')
                return b'{"access_token":"mock"}'
            c.request=request; c.authenticate(); self.assertEqual(c.token,'mock')
if __name__=='__main__': unittest.main(verbosity=2)
