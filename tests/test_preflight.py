import tempfile
import unittest
from pathlib import Path
from PIL import Image
from printpreflight import inspect
from printpreflight.__main__ import main

class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'sample.png'
        Image.new('RGBA', (1200, 600)).save(self.path, dpi=(300,300))
    def test_effective_ppi(self):
        r = inspect(self.path, 101.6, 50.8, 300)
        self.assertEqual(r.effective_ppi, (300,300))
        self.assertEqual(r.required_pixels, (1200,600))
        self.assertNotIn('LOW_PPI', r.warnings)
        self.assertTrue(r.has_alpha)
        self.assertAlmostEqual(r.embedded_dpi[0],300,places=1)
    def test_low_and_aspect(self):
        r = inspect(self.path, 400,400,150,require_cmyk=True)
        self.assertIn('LOW_PPI',r.warnings)
        self.assertIn('ASPECT_MISMATCH',r.warnings)
        self.assertIn('NOT_CMYK',r.warnings)
    def test_orientation(self):
        p = self.path.with_suffix('.jpg')
        e = Image.Exif(); e[274] = 6
        Image.new('RGB',(120,60)).save(p,exif=e)
        self.assertEqual(inspect(p,50,100).pixels,(60,120))
    def test_invalid(self):
        for x in (0,-1,float('nan'),float('inf')):
            with self.assertRaises(ValueError): inspect(self.path,x,100)
    def test_cli_error(self):
        self.assertEqual(main(['missing.png','--width-mm','100','--height-mm','100','--json']),2)

if __name__ == '__main__': unittest.main()
