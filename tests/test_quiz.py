import sys,unittest,ast,json,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'teleforge'))
from generator import defaults,template,validate,files
from quiz_engine import begin,answer,advance
class TestQuiz(unittest.TestCase):
    def setUp(self):self.q=template('Quiz')['quiz']
    def test_all_scores(self):
        for choices in itertools.product([0,1],repeat=2):
            s=begin(self.q)
            for i in choices:
                self.assertIsNotNone(answer(self.q,s,i));self.assertTrue(advance(self.q,s))
            self.assertEqual(s['score'],sum(choices));self.assertEqual(s['index'],2)
    def test_duplicate(self):
        s=begin(self.q);self.assertIsNotNone(answer(self.q,s,1));self.assertIsNone(answer(self.q,s,1));self.assertEqual(s['score'],1)
    def test_no_skip(self):self.assertFalse(advance(self.q,begin(self.q)))
    def test_expired(self):
        self.q['timer']=5;s=begin(self.q,now=0);self.assertIn('expired',answer(self.q,s,1,now=5));self.assertEqual(s['score'],0)
    def test_random(self):
        self.q['randomize']=True;self.assertEqual(sorted(begin(self.q)['order']),[0,1])
    def test_export(self):
        f=files(template('Quiz'));self.assertIn('quiz_engine.py',f);ast.parse(f['quiz_engine.py']);self.assertEqual(len(json.loads(f['config.json'])['quiz']['questions']),2)
    def test_no_quiz(self):self.assertNotIn('quiz_engine.py',files(defaults()))
    def test_wrong_index(self):
        c=template('Quiz');c['quiz']['questions'][0]['correct']=9
        with self.assertRaises(ValueError):validate(c)
