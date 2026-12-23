import unittest
from unittest.mock import patch
from io import StringIO
from demo_cli import main

class CheckpointIOFailure(unittest.TestCase):
    def test_write_failure_keeps_session_running(self):
        with patch("builtins.input",side_effect=["save",".","quit"]), patch("demo_cli.write_checkpoint",side_effect=OSError("disk")), patch("sys.stdout",new_callable=StringIO) as out:
            main("unused.json")
        self.assertIn("磁碟存檔失敗",out.getvalue())
        self.assertIn("19:31",out.getvalue())

    def test_read_failure_keeps_session_running(self):
        with patch("builtins.input",side_effect=["load",".","quit"]), patch("demo_cli.Path.is_file",return_value=True), patch("demo_cli.Path.read_text",side_effect=OSError("disk")), patch("sys.stdout",new_callable=StringIO) as out:
            main("unused.json")
        self.assertIn("存檔讀取失敗",out.getvalue())
        self.assertIn("19:31",out.getvalue())
