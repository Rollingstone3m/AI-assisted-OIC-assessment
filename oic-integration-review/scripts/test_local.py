import unittest, tempfile, pathlib, zipfile, json
from workspace import create
from extract_archives import extract
from oic_client import Client
class Tests(unittest.TestCase):
    def test_workspace(self):
        with tempfile.TemporaryDirectory() as t:
            p=create(t,'INT-001'); self.assertTrue((p/'01-design').is_dir()); m=p/'integration-manifest.md'; m.write_text('preserve'); create(t,'INT-001'); self.assertEqual(m.read_text(),'preserve')
            with self.assertRaises(ValueError): create(t,'../bad')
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
if __name__=='__main__': unittest.main(verbosity=2)
