import unittest
from api.index import analyze
class Tests(unittest.TestCase):
    def test_syntax(self):
        self.assertEqual(analyze('def x(')[0]['rule'],'Syntax')
    def test_mutable(self):
        self.assertEqual(analyze('def f(x=[]): pass')[0]['rule'],'Mutable default')
    def test_clean(self):
        self.assertEqual(analyze('print(1)'),[])
