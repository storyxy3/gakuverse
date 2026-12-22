"""Exercise the source diff on a synthetic Unity project without a game install."""
from pathlib import Path
import subprocess
import tempfile
import unittest

from live import generate

SAMPLE = """namespace Campus.OutGame
{
    public class OutGameScenePresenter : Presenter
    {
        protected override void OnNodeWillChange() { }
        protected override void OnNodeDidChange() { }
        protected override void OnDestroy() { base.OnDestroy(); }
    }
}
"""


class LiveTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.path = self.root / "Assets/OutGameScenePresenter.cs"
        self.path.parent.mkdir()

    def test_apply(self):
        for eol in ("\n", "\r\n"):
            original = SAMPLE.replace("\n", eol).encode()
            self.path.write_bytes(original)
            diff = generate(self.root).encode()
            self.assertEqual(original, self.path.read_bytes())
            for flags in (["--check"], []):
                subprocess.run(["git", "apply", *flags, "-"], input=diff,
                               cwd=self.root, check=True)
            updated = self.path.read_text()
            for value in (1, 2, 3):
                self.assertEqual(updated.count(f"liveTransitionPhase = {value};"), 1)
            self.assertIn("base.OnDestroy();", updated)
            with self.assertRaises(ValueError):
                generate(self.root)

    def test_missing_or_duplicate(self):
        for text in (SAMPLE.replace("OnNodeDidChange", "Other"), SAMPLE + SAMPLE):
            self.path.write_text(text)
            with self.assertRaises(ValueError):
                generate(self.root)


if __name__ == "__main__":
    unittest.main()
