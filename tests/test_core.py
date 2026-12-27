import unittest
from unittest.mock import patch
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import campusdesk as c

class CoreTests(unittest.TestCase):
    def setUp(self):
        chunks=[{'id':0,'page':1,'text':'AL3451 Machine Learning has three credits.','course_code':'AL3451'},
                {'id':1,'page':2,'text':'Human Values and Ethics GE3791.','course_code':'GE3791'}]
        self.r=c.Retriever({'chunks':chunks,'focused_chunks':chunks,'catalogue':{'AL3451':'Machine Learning','GE3791':'Human Values and Ethics'}})
    def test_code_retrieval(self):
        for method in ('bm25','hybrid'):
            self.assertEqual(self.r.search('AL3451',method)[0]['page'],1)
    def test_empty_retrieval_abstains_without_model(self):
        with patch.object(c,'infer') as model:
            result=c.ask('zxqvunknown',self.r)
            self.assertTrue(result['abstained']);model.assert_not_called()
    def test_invalid_page_is_flagged(self):
        with patch.object(c,'infer',return_value={'answer':'Three credits [p.999]','usage':{}}):
            self.assertFalse(c.ask('AL3451',self.r)['citation_valid'])
    def test_valid_page_is_recognised(self):
        with patch.object(c,'infer',return_value={'answer':'Three credits [p.1]','usage':{}}):
            self.assertTrue(c.ask('AL3451',self.r)['citation_valid'])
    def test_remote_model_rejected(self):
        with self.assertRaises(ValueError): c.infer('hello',[],endpoint='https://example.com')
    def test_input_limits(self):
        for question in ('', 'a'*1501):
            with self.assertRaises(ValueError):c.ask(question,self.r)
    def test_bad_method_rejected(self):
        with self.assertRaises(ValueError):self.r.search('AI',method='remote')
    def test_focused_course_code(self):
        result=self.r.search('What is the course code for Machine Learning?','focused')
        self.assertEqual(len(result),1);self.assertIn('AL3451',result[0]['text'])
    def test_question_requires_text(self):
        with self.assertRaises(ValueError):c.ask(42,self.r)

if __name__=='__main__':unittest.main()
