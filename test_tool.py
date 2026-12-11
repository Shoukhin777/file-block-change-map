# Created and owned by Shoukhin.
import unittest,tempfile
from pathlib import Path
from tool import compare,MAX_BLOCK
class Tests(unittest.TestCase):
    def run_case(self,a,b,block=4):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);(p/"a").write_bytes(a);(p/"b").write_bytes(b);return compare(p/"a",p/"b",block)
    def test_equal(self):self.assertTrue(self.run_case(b"abcdef",b"abcdef")["identical"])
    def test_empty(self):self.assertEqual(self.run_case(b"",b"")["blocks_compared"],0)
    def test_one(self):self.assertEqual(self.run_case(b"abcd1234",b"abxd1234")["ranges"],[[0,4]])
    def test_adjacent(self):self.assertEqual(self.run_case(b"abcdefgh",b"12345678")["ranges"],[[0,8]])
    def test_separate(self):self.assertEqual(self.run_case(b"aaaabbbbcccc",b"xxxxbbbbzzzz")["ranges"],[[0,4],[8,12]])
    def test_partial(self):
        r=self.run_case(b"abcd",b"abcdxy");self.assertEqual(r["ranges"],[[4,6]]);self.assertEqual(r["changed_span_bytes"],2)
    def test_truncate(self):self.assertEqual(self.run_case(b"abcdef",b"abcde")["ranges"],[[4,6]])
    def test_invalid_block(self):
        for block in (0,True,MAX_BLOCK+1):
            with self.assertRaises(ValueError):self.run_case(b"x",b"x",block)
    def test_directory(self):
        with tempfile.TemporaryDirectory() as t:
            with self.assertRaises(ValueError):compare(t,t)
