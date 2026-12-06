"""Contrast calculations on the actual Studio token definitions."""
from pathlib import Path
import re
import unittest
from test_design_tokens import contrast

ROOT=Path(__file__).resolve().parents[1]

class StudioContrastTests(unittest.TestCase):
    def test_all_text_surface_and_status_pairs_meet_aa(self):
        source=(ROOT/'static/css/admin-tokens.css').read_text(encoding='utf-8')
        for mode,body in enumerate(re.findall(r'\{([^}]+)\}',source)[:2]):
            colors=dict(re.findall(r'(--studio-[\w-]+)\s*:\s*(#[0-9a-fA-F]{6})\s*;',body))
            for ink in ('text','muted','primary'):
                for background in ('bg','surface','surface-2','accent-soft'):
                    with self.subTest(mode=mode,ink=ink,background=background):
                        self.assertGreaterEqual(contrast(colors['--studio-'+ink],colors['--studio-'+background]),4.5)
            for role in ('success','danger','warning'):
                self.assertGreaterEqual(contrast(colors['--studio-'+role],colors['--studio-'+role+'-soft']),4.5)
            for background in ('primary','primary-hover'):
                self.assertGreaterEqual(contrast(colors['--studio-on-primary'],colors['--studio-'+background]),4.5)

if __name__=='__main__':unittest.main()
