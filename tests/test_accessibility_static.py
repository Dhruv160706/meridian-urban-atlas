import re
import unittest
from pathlib import Path

BASE=Path(__file__).resolve().parents[1]

def rgb(hex_value):
    value=hex_value.lstrip("#")
    return [int(value[i:i+2],16)/255 for i in (0,2,4)]

def luminance(hex_value):
    channels=[v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4 for v in rgb(hex_value)]
    return .2126*channels[0]+.7152*channels[1]+.0722*channels[2]

def contrast(a,b):
    x,y=sorted((luminance(a),luminance(b)),reverse=True)
    return (x+.05)/(y+.05)

class AccessibilityStaticTests(unittest.TestCase):
    def test_semantic_landmarks_and_named_controls(self):
        html=(BASE/"frontend"/"index.html").read_text(encoding="utf-8")
        self.assertIn("<header",html);self.assertIn('module-nav',html);self.assertIn('aria-label="Main modules"',html)
        self.assertIn('<main id="app-main"',html);self.assertIn('aria-label="Switch to dark theme"',html)
        self.assertIn('for="global-search"',html);self.assertIn('aria-labelledby="detail-title"',html)
        self.assertIn('aria-live="polite"',html)

    def test_primary_light_and_dark_text_tokens_meet_aa(self):
        pairs=[("#0f172a","#f8fafc"),("#475569","#ffffff"),("#64748b","#ffffff"),("#1d4ed8","#ffffff"),("#0f766e","#ffffff"),("#ffffff","#2563eb"),("#ffffff","#1c5d4d"),("#f8fafc","#111827"),("#cbd5e1","#111827"),("#94a3b8","#111827")]
        for foreground,background in pairs:self.assertGreaterEqual(contrast(foreground,background),4.5,(foreground,background))

if __name__=="__main__":unittest.main()
