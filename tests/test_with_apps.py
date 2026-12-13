"""The whole path with the real apps. Each test is skipped when its app isn't installed, or with SKIP_APPS=1."""
import os, shutil, tempfile, unittest
import helpers, apps


def needs(*names):
    missing = [n for n in names if os.environ.get("SKIP_APPS") or not apps.locate(n)]
    return unittest.skipIf(missing, "needs " + ", ".join(missing))


class WithApps(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(prefix="a folder with spaces "); self.addCleanup(t.cleanup); self.d = t.name
        os.mkdir(os.path.join(self.d, "media"))
        for f in os.listdir(os.path.join(helpers.ROOT, "examples")):
            if f.endswith(".json"):
                shutil.copy(os.path.join(helpers.ROOT, "examples", f), self.d)

    def script(self, *a):
        code, out = helpers.run(*a, cwd=self.d); self.assertEqual(code, 0, out); return out

    @needs("soundcraft")
    def test_song(self):
        self.assertIn('"warnings": []', self.script("song.py", os.path.join(self.d, "song-lofi.json")))

    @needs("effectcraft")
    def test_video(self):
        from PIL import Image
        m = os.path.join(self.d, "media")
        for i in (1, 2):
            helpers.ffmpeg("-f", "lavfi", "-i", "testsrc2=s=540x960:r=30:d=6", "-pix_fmt", "yuv420p", os.path.join(m, f"clip-{i}.mp4"))
            Image.new("RGB", (900, 1200), "#3B6E8F").save(os.path.join(m, f"photo-{i}.jpg"))
        helpers.clicks(os.path.join(m, "song.wav"), 110, seconds=20)
        self.assertIn("rendered", self.script("cut.py", os.path.join(self.d, "edit-cut.json")))
        self.assertGreater(os.path.getsize(os.path.join(self.d, "edit-cut.mp4")), 50_000)

    @needs("blender")
    def test_3d(self):
        self.script("blend.py", os.path.join(helpers.SCRIPTS, "meshfix_test.py"), os.path.join(self.d, "mesh"))


if __name__ == "__main__":
    unittest.main()
