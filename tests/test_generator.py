import sys, unittest,tempfile,zipfile,ast,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'teleforge'))
from generator import *
class TestGenerator(unittest.TestCase):
    def test_templates(self):
        for kind in ['Custom','File','Quiz','Forwarding','Moderation']:
            with self.subTest(kind=kind): ast.parse(files(template(kind))['bot.py'])
    def test_export(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bot.zip'; export(template('Custom'),p)
            with zipfile.ZipFile(p) as z:
                self.assertIn('CustomBot/.env.example',z.namelist()); self.assertNotIn('CustomBot/.env',z.namelist()); ast.parse(z.read('CustomBot/bot.py'))
    def test_workflow(self):
        c=defaults(); c['flows']['report']=[dict(action='Ask',value='Room?',target=''),dict(action='If equals',value='100',target='3'),dict(action='Send',value='Other',target=''),dict(action='Save',value='room',target='')]; validate(c)
        c['flows']['report'][1]['target']='0'
        with self.assertRaises(ValueError):validate(c)
    def test_nested(self):
        c=template('Custom');c['buttons'][0].update(action='Open submenu',value='help')
        with self.assertRaises(ValueError):validate(c)
        c['menus']['help']='Help'; validate(c)
    def test_mongo(self):
        c=defaults(); c['database']='MongoDB'; f=files(c); self.assertIn('pymongo',f['requirements.txt']); self.assertIn('MONGO_URI=',f['.env.example'])
    def test_forward(self):
        c=defaults();c['forwarding'].update(enabled=True,source=-100,destination=-100)
        with self.assertRaises(ValueError):validate(c)
        c['forwarding']['destination']=-200;validate(c)
    def test_invalid_name(self):
        for n in ['../bad','CON','NUL']:
            with self.subTest(n=n),self.assertRaises(ValueError):validate(defaults(n))
    def test_invalid_url(self):
        c=template('Custom');c['buttons'][0].update(action='Open URL',value='javascript:bad')
        with self.assertRaises(ValueError):validate(c)
    def test_custom_code(self):
        c=defaults();c['_custom_code']='secret'; f=files(c,'print(1)');self.assertEqual(f['bot.py'],'print(1)');self.assertNotIn('_custom_code',json.loads(f['config.json']))
        with self.assertRaises(SyntaxError):files(c,'def')
    def test_old_config(self):
        c={'name':'Legacy','welcome':'Hi','allowed_users':[],'buttons':[{'label':'Hi','action':'Send message','value':'Hi'}],'replies':[]}; self.assertEqual(validate(c)['buttons'][0]['menu'],'main')
