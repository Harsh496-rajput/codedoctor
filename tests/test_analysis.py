import unittest
from api.index import analyze
class Tests(unittest.TestCase):
    def test_syntax(self):
        self.assertEqual(analyze('def x(')[0]['rule'],'Syntax')
    def test_mutable(self):
        self.assertEqual(analyze('def f(x=[]): pass')[0]['rule'],'Mutable default')
    def test_clean(self):
        self.assertEqual(analyze('print(1)'),[])

    def test_comprehension_defaults(self):
        for expr in ('[i for i in xs]', '{i for i in xs}', '{i:i for i in xs}'):
            with self.subTest(expr=expr):
                result = analyze(f'async def f(*, cache={expr}): pass')
                self.assertEqual([f['rule'] for f in result], ['Mutable default'])

    def test_lambda_defaults(self):
        self.assertEqual(analyze('f = lambda items=[]: items')[0]['rule'], 'Mutable default')
        self.assertEqual(analyze('f = lambda x=None: []'), [])
