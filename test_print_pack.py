"""Check the public print command with both common UTF-8 file formats."""

import codecs
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path


@unittest.skipUnless(find_spec("reportlab"), "Install ReportLab to run print-pack tests")
class PrintPackTests(unittest.TestCase):
    def test_utf8_signature_preserves_printed_output(self):
        project = Path(__file__).resolve().parent
        source = (project / "digital-inclusion" / "sheets.json").read_bytes()
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            results = []
            for name, prefix in (("plain", b""), ("with-signature", codecs.BOM_UTF8)):
                sheet = folder / (name + ".json")
                pdf = folder / (name + ".pdf")
                sheet.write_bytes(prefix + source.removeprefix(codecs.BOM_UTF8))
                subprocess.run([sys.executable, str(project / "build_print_pack.py"),
                                str(sheet), str(pdf)], check=True)
                results.append(pdf.read_bytes())
            self.assertTrue(results[0].startswith(b"%PDF-"))
            self.assertEqual(results[0], results[1])
