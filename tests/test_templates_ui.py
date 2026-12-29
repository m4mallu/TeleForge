import sys, unittest, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'teleforge'))
from generator import template, normalize, visible_tabs, TEMPLATES, defaults
class TestDynamicTemplates(unittest.TestCase):
    def test_template_roundtrip(self):
        for kind in TEMPLATES:
            c=template(kind); c['name']='RenamedProject'
            self.assertEqual(normalize(json.loads(json.dumps(c)))['template'],kind)
    def test_specialized_tabs(self):
        for kind,tab in [('Quiz','Quiz builder'),('File','File management'),('Forwarding','Source & destination'),('Moderation','Moderation rules')]:
            tabs=visible_tabs(kind); self.assertIn(tab,tabs); self.assertIn('Export & settings',tabs); self.assertEqual('Quiz builder' in tabs,kind=='Quiz')
    def test_show_all(self):
        for kind in TEMPLATES:self.assertEqual(visible_tabs(kind,True),visible_tabs('Custom'))
    def test_legacy_quiz(self):
        c=template('Quiz'); del c['template']; c['name']='Renamed'; self.assertEqual(normalize(c)['template'],'Quiz')
    def test_legacy_mixed(self):
        c=template('Quiz'); del c['template']; c['files']=True; self.assertEqual(normalize(c)['template'],'Custom')
    def test_legacy_empty_forwarding(self):
        c=template('Forwarding'); del c['template']; self.assertEqual(normalize(c)['template'],'Forwarding')
    def test_installer_shortcut(self):
        s=(Path(__file__).resolve().parents[1]/'installer'/'TeleForge.iss').read_text(); self.assertIn('Name: "{group}\\Uninstall TeleForge"; Filename: "{uninstallexe}"',s); self.assertIn('AppId=TeleForge.M4Mallu',s)
