import unittest
from harness_chat.cli import answer
from harness_profiler.core import Run,Span
class Tests(unittest.TestCase):
    def test_heatmap(self):
        r=[Run(v,'t',0,'m',v,'e','v',100,True,0,spans=[Span('model',0,80)]) for v in ['a','b']];self.assertIn('80ms',answer('heatmap',r,'a','b'))
    def test_unknown(self): self.assertIn('Supported',answer('hello',[],'a','b'))
