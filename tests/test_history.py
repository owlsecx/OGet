import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from oget import history


class HistoryTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "history.json"
        replace = patch.object(history, "HISTORY_FILE", self.path)
        replace.start()
        self.addCleanup(replace.stop)

    def display(self):
        with redirect_stdout(io.StringIO()) as output:
            history.show_history()
        return output.getvalue()

    def test_new_entry(self):
        history.log_download("https://u:secret@example.org:9443/secret?q=secret#secret",
                             "", 0, "failed")
        raw = self.path.read_text()
        row = json.loads(raw)[0]
        self.assertEqual(row["url"], "https://example.org:9443")
        self.assertNotIn("secret", raw)
        self.assertNotIn("_history_url(url)", row)
        self.assertIn(row["url"], self.display())

    def test_both_legacy_keys(self):
        for key in ("url", "_history_url(url)"):
            self.path.write_text(json.dumps([{key: "https://example.org/secret"}]))
            output = self.display()
            self.assertIn("https://example.org", output)
            self.assertNotIn("secret", output)

    def test_filename_priority(self):
        history.log_download("https://example.org/a", "/tmp/test.txt", 7, "ok")
        self.assertIn("test.txt", self.display())
        self.assertNotIn("example.org", self.display())
