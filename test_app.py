"""Regression tests for the offline invoice generator. Run with python -m unittest."""
import csv
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import app


def parse(rows):
    return app.read_items(io.StringIO(app.HEADER + "\n" + rows))


class InvoiceTests(unittest.TestCase):
    def test_interleaved_invoices_keep_separate_totals(self):
        page = app.render(parse("A,One,x,3,0.10\nB,Two,y,1,5\nA,One,z,2,0.20"))
        _, first, second = page.split("<article>")
        self.assertIn("<h1>A</h1>", first)
        self.assertIn("<td>0.70</td>", first)
        self.assertIn("<h1>B</h1>", second)
        self.assertIn("<td>5.00</td>", second)
        self.assertNotIn("<td>0.70</td>", second)

    def test_large_total_retains_last_cent(self):
        page = app.render(parse("A,One,x,1000001,999999999999.99"))
        self.assertIn("<td>1000000999999989999.99</td>", page)

    def test_html_escaping_in_all_text_fields(self):
        page = app.render(parse('<id>,A & B,"<b>Logo</b>, ""blue""",1,0'))
        for expected in ("&lt;id&gt;", "A &amp; B",
                         "&lt;b&gt;Logo&lt;/b&gt;, &quot;blue&quot;"):
            self.assertIn(expected, page)
        self.assertNotIn("<b>Logo", page)

    def test_customer_conflict(self):
        with self.assertRaisesRegex(ValueError, "conflicting customers"):
            parse("A,One,x,1,1\nA,Two,x,1,1")

    def test_reject_invalid_numbers(self):
        for pair in ("0,1", "-1,1", "1.5,1", "1,-1", "1,1.005", "1,NaN", "1,1e2"):
            with self.subTest(pair=pair), self.assertRaises(ValueError):
                parse("A,One,x," + pair)

    def test_invalid_structure(self):
        for rows in ("", "A,One,x,1", "A,One, ,1,1", "A,One,x,1,1,extra"):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                parse(rows)
        with self.assertRaises(ValueError):
            app.read_items(io.StringIO("id,total\nA,10"))
        with self.assertRaises(csv.Error):
            parse('A,One,"unfinished,1,1')

    def test_csv_cli_and_overwrite_protection(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "items.csv"
            target = Path(folder) / "output.html"
            source.write_text(app.HEADER + '\nA,Café,"Paper, A4",2,1.5\n',
                              encoding="utf-8-sig")
            cmd = [sys.executable, app.__file__, str(source), "-o", str(target)]
            subprocess.run(cmd, check=True, capture_output=True)
            page = target.read_text(encoding="utf-8")
            for value in ("Café", "Paper, A4", "<td>3.00</td>"):
                self.assertIn(value, page)
            target.write_text("keep", encoding="utf-8")
            result = subprocess.run(cmd, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(target.read_text(encoding="utf-8"), "keep")


if __name__ == "__main__":
    unittest.main()
