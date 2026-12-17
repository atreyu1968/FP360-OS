import json
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
class BrandTest(unittest.TestCase):
    def test_wallpaper(self):
        palette=json.loads((ROOT/"branding/palette.json").read_text())
        svg=ET.parse(ROOT/"branding/wallpaper.svg").getroot()
        self.assertEqual(svg.attrib["viewBox"],"0 0 1920 1080")
        self.assertEqual([x.text for x in svg.iter("{http://www.w3.org/2000/svg}text")],["FP360 OS"])
        for x in svg.iter():
            for k in ("fill","stroke","stop-color"):
                v=x.get(k,"")
                if v.startswith("#"): self.assertIn(v,palette["colors"].values())
