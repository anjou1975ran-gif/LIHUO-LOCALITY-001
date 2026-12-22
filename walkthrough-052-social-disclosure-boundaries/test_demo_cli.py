import unittest
from unittest.mock import patch
from io import StringIO
from contextlib import redirect_stdout
from demo_cli import main

class DemoCLITests(unittest.TestCase):
    def test_scripted_play_save_load_continue(self):
        commands=["去廚房","save",".","load",".","觀察","quit"]
        out=StringIO()
        with patch("builtins.input",side_effect=commands),redirect_stdout(out):
            main()
        text=out.getvalue()
        self.assertIn("豪門壽宴",text)
        self.assertIn("暫存完成",text)
        self.assertIn("19:31",text)
        self.assertEqual(text.count("19:32"),2)
        self.assertIn("R_LINSISI",text)
        self.assertNotIn("R_XIAXIN",text)
        self.assertIn("OBSERVED",text)
