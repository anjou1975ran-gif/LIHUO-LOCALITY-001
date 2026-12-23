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

    def test_disk_save_across_processes(self):
        import tempfile
        import subprocess
        import sys
        from pathlib import Path
        with tempfile.TemporaryDirectory() as folder:
            save = Path(folder)/"demo.json"
            cli = Path(__file__).with_name("demo_cli.py")
            command = [sys.executable,str(cli),"--save-path",str(save)]
            first = subprocess.run(command,input="去廚房\nsave\nquit\n",
                text=True,capture_output=True,check=True,encoding="utf-8")
            self.assertTrue(save.is_file())
            second = subprocess.run(command,input="load\n.\nquit\n",
                text=True,capture_output=True,check=True,encoding="utf-8")
            self.assertIn("19:32",second.stdout)
            self.assertIn("R_LINSISI",second.stdout)
            self.assertNotIn("R_XIAXIN",second.stdout)

    def test_invalid_disk_save_preserves_active_session(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as folder:
            save = Path(folder)/"demo.json"
            save.write_text("{broken",encoding="utf-8")
            out = StringIO()
            with patch("builtins.input",side_effect=["去廚房","load",".","quit"]),redirect_stdout(out):
                main(save)
            self.assertIn("存檔無效，保留目前遊戲",out.getvalue())
            self.assertIn("19:32",out.getvalue())
            self.assertNotIn("R_XIAXIN",out.getvalue())

    def test_dialogue_through_cli_and_scene_boundary(self):
        out = StringIO()
        with patch("builtins.input",side_effect=["問林思思今晚安排","問夏鑫今晚安排","去廚房","問林思思今晚安排","quit"]),redirect_stdout(out):
            main()
        text = out.getvalue()
        self.assertIn('"status": "HOLD"',text)
        self.assertEqual(text.count('"status": "DIALOGUE"'),2)
        self.assertEqual(text.count("夏天成即將宣布重要安排"),2)
        self.assertIn("19:33",text)
