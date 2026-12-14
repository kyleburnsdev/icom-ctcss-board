"""Offline decoder cases; no hardware access."""
import importlib.util
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
spec=importlib.util.spec_from_file_location('encoder',Path(__file__).resolve().parents[1]/'check-encoder.py')
encoder=importlib.util.module_from_spec(spec)
spec.loader.exec_module(encoder)
def decode(states):
    return encoder.evaluate([{'time_us':i*1000,'state':s} for i,s in enumerate(states)])
class EncoderTests(unittest.TestCase):
    def test_forward(self): self.assertEqual(decode([7,5,4,6,7])['net_transitions'],4)
    def test_reverse(self): self.assertEqual(decode([7,6,4,5,7])['net_transitions'],-4)
    def test_bounce(self): self.assertEqual(decode([7,5,7,5,4,6,7])['net_transitions'],4)
    def test_diagonal(self):
        self.assertEqual(decode([7,4])['invalid_diagonals'],1)
        self.assertEqual(decode([7,4])['net_transitions'],0)
    def test_switch(self):
        self.assertEqual(decode([7,3,7])['raw_switch_presses'],1)
        self.assertEqual(decode([7,3,7])['raw_switch_releases'],1)
        self.assertEqual(decode([7,3,7])['net_transitions'],0)
if __name__=='__main__': unittest.main()
