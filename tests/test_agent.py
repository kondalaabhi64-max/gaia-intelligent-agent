"""Offline regression tests against the preserved V4 notebook (no GPU or API key)."""
import ast
import json
import operator
import re
import unittest
from functools import lru_cache
from pathlib import Path
from unittest.mock import Mock

NOTEBOOK = Path(__file__).resolve().parents[1] / 'GAIA_Intelligent_Agent_V4_Public.ipynb'
CELLS = json.loads(NOTEBOOK.read_text(encoding='utf-8'))['cells']


def namespace():
    # Load definitions only: never run notebook setup, downloads or evaluation.
    env = dict(ast=ast, operator=operator, re=re, lru_cache=lru_cache,
               requests=Mock(), TAVILY_API_KEY='offline-test', search_count=0,
               MAX_SEARCH_CALLS=2, search_blocked=False)
    for cell in CELLS:
        if cell['cell_type'] != 'code':
            continue
        source = ''.join(cell['source'])
        if source.lstrip().startswith('%'):
            continue
        tree = ast.parse(source)
        nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef)
                 or (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'operators' for t in n.targets))]
        exec(compile(ast.Module(body=nodes, type_ignores=[]), str(NOTEBOOK), 'exec'), env)
    return env


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.env = namespace()

    def test_notebook_clean(self):
        for cell in CELLS:
            if cell['cell_type'] == 'code':
                self.assertEqual(cell['outputs'], [])
                self.assertIsNone(cell['execution_count'])

    def test_calculator(self):
        calc = self.env['calculator']
        self.assertEqual(calc('2*(7-3)+5%3'), 10)
        self.assertEqual(calc('-8/4'), -2)

    def test_calculator_rejects_invalid(self):
        calc = self.env['calculator']
        for expr in ['1/0', 'abs(5)', '__import__("os")', '2**3']:
            self.assertTrue(calc(expr).startswith('Calculation error:'))

    def test_symbolic_table(self):
        table = '|*|x|y|\n|---|---|---|\n|x|x|x|\n|y|y|y|'
        self.assertEqual(self.env['analyze_operation_table'](table), 'x, y')
        self.assertIsNone(self.env['analyze_operation_table']('invalid'))

    def test_text_normalization(self):
        text = 'if you write the answer in the box'
        self.assertEqual(self.env['normalize_question'](text[::-1]), text)
        self.assertEqual(self.env['normalize_question'](text), text)

    def test_search_cache_and_budget(self):
        response = self.env['requests'].post.return_value
        response.status_code = 200
        response.json.return_value = {'results': [{'title': 'Example', 'content': 'Evidence', 'url': 'https://example.org'}]}
        search = self.env['tavily_search']
        self.assertIn('Evidence', search('first'))
        self.assertIn('https://example.org', search('first'))
        self.assertEqual(self.env['requests'].post.call_count, 1)
        search('second')
        with self.assertRaisesRegex(RuntimeError, 'budget'):
            search('third')
        self.assertEqual(self.env['requests'].post.call_count, 2)

    def test_rate_limit_stops_search(self):
        response = self.env['requests'].post.return_value
        response.status_code = 429
        response.raise_for_status.side_effect = RuntimeError('rate limit')
        with self.assertRaisesRegex(RuntimeError, 'rate limit'):
            self.env['tavily_search']('first')
        with self.assertRaisesRegex(RuntimeError, 'blocked'):
            self.env['tavily_search']('second')
        self.assertEqual(self.env['requests'].post.call_count, 1)

    def test_research_refines_query(self):
        self.env['tavily_search'] = Mock(side_effect=['partial evidence', 'complete evidence'])
        self.env['ask_ai'] = Mock(side_effect=['Unknown', 'refined query', 'example answer'])
        self.assertEqual(self.env['deep_research']('initial query'), 'example answer')
        self.assertEqual(self.env['tavily_search'].call_count, 2)

    def test_calculator_routing(self):
        self.env['ask_ai'] = Mock(side_effect=['CALCULATOR', '6*7'])
        self.assertEqual(self.env['intelligent_agent']('Multiply six by seven'), '42')


if __name__ == '__main__':
    unittest.main()
