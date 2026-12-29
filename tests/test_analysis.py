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

    def test_repeated_dictionary_key(self):
        findings = analyze("data = {\n 'mode': 'a',\n 'mode': 'b'\n}")
        self.assertEqual([(f['line'], f['rule']) for f in findings], [(3, 'Duplicate dictionary key')])
        self.assertIn('line 2', findings[0]['message'])

    def test_dictionary_equality_and_scope(self):
        self.assertEqual(analyze("{1: 'one', True: 'two'}")[0]['rule'], 'Duplicate dictionary key')
        self.assertEqual(analyze("{'a': {'a': 1}, x: 2, **other}"), [])

    def test_tuple_assertion_points_to_the_assert_line(self):
        findings = analyze('value = 0\nassert (value > 0, "must be positive")')
        self.assertEqual([(f['line'], f['rule']) for f in findings], [(2, 'Always true assertion')])

    def test_valid_assertions_and_variable_length_unpacking(self):
        for statement in ('assert value > 0, "message"', 'assert (ok)', 'assert ()',
                          'assert (*values,)', 'assert (x, y) == expected'):
            with self.subTest(statement=statement):
                self.assertEqual(analyze(statement), [])
