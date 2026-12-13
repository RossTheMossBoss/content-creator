"""The edit list: right timing, no code or paths smuggled in, and a warning when the sound is too loud.
EffectCraft is replaced by a stand-in, so these run anywhere."""
import contextlib, io, json, os, re, subprocess, sys, tempfile, unittest
from unittest import mock
import helpers, cut

REAL = subprocess.run


class Cut(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.d = os.path.join(t.name, "job"); os.mkdir(self.d)
        from PIL import Image
        Image.new("RGB", (540, 960), "#336699").save(os.path.join(self.d, "p.jpg"))
        self.calls = []; self.volume = "0.2"

    def fake(self, args, *a, **k):
        if args[0] != "EFFECTCRAFT":
            return REAL(args, *a, **k)
        self.calls.append(args[1])
        if args[1] == "render":
            helpers.ffmpeg("-f", "lavfi", "-i", "color=s=64x64:d=2", "-f", "lavfi", "-i", "sine=f=440:d=2", "-af",
                           f"volume={self.volume}*8", "-shortest", args[args.index("--out") + 1])
        return subprocess.CompletedProcess(args, 0, "built", "")

    def cut(self, spec, *flags):
        """Returns (what it printed, the generated script or None)."""
        p = os.path.join(self.d, "edit.json")
        json.dump({"size": [540, 960], "clips": [{"src": "p.jpg", "dur": 1}], **spec}, open(p, "w"))
        out = io.StringIO()
        with mock.patch.object(cut.apps, "find", lambda app: "EFFECTCRAFT"), mock.patch.object(subprocess, "run", self.fake), \
                mock.patch.object(sys, "argv", ["cut.py", p, *flags]), contextlib.redirect_stdout(out):
            try:
                cut.main()
            except SystemExit as e:
                return f"{out.getvalue()}{e}", None
        f = [x for x in os.listdir(self.d) if x.endswith(".jsx")]
        return out.getvalue(), open(os.path.join(self.d, f[0]), encoding="utf-8").read() if f else None

    def starts(self, jsx):
        return [float(x) for x in re.findall(r"^var c\d+ = EK\.place\(.*?, 100, ([\d.]+),", jsx, re.M)]

    def test_clips_follow_each_other(self):
        _, jsx = self.cut({"clips": [{"src": "p.jpg", "dur": d} for d in (1, 0.5, 2)]}, "--frames-only")
        self.assertEqual(self.starts(jsx), [0, 1, 1.5]); self.assertIn("540, 960, 1, 3.5000, 30", jsx)

    def test_clips_snap_to_the_beat(self):
        helpers.clicks(os.path.join(self.d, "m.wav"), 120)
        clips = [{"src": "p.jpg", "beats": b} for b in (2, 4, 2)]
        for bpm in ("auto", 120):
            with self.subTest(bpm=bpm):
                _, jsx = self.cut({"music": {"src": "m.wav", "bpm": bpm, **({"first_beat": 0} if bpm == 120 else {})}, "clips": clips}, "--frames-only")
                for got, want in zip(self.starts(jsx), (0, 1, 3)):
                    self.assertAlmostEqual(got, want, delta=0.04)

    def test_numbers_cannot_carry_code(self):
        bad = '0);writeLn("INJECTED");(0'
        img, txt, clip = {"src": "p.jpg", "at": 0}, {"text": "Hi", "at": 0}, {"src": "p.jpg", "dur": 1}
        cases = [{"images": [{**img, k: bad}]} for k in ("x", "y", "width", "at", "dur")] + \
                [{"texts": [{**txt, k: bad}]} for k in ("x", "y", "size", "at", "dur", "stroke")] + \
                [{"clips": [{**clip, k: bad}]} for k in ("dur", "from", "speed", "fx", "fy", "move_amt", "audio_db")] + \
                [{"music": {"src": "m.wav", "bpm": 120, k: bad}} for k in ("db", "from", "fade_out")] + \
                [{"fps": bad}, {"size": [540, bad]}, {"tail": bad}, {"fps": True}, {"fps": float("nan")}]
        for c in cases:
            with self.subTest(case=c):
                out, jsx = self.cut(c, "--frames-only")
                self.assertIsNone(jsx); self.assertIn("must be a number", out); self.assertEqual(self.calls, [])

    def test_text_fields_stay_text(self):
        bad = '");writeLn("INJECTED");("'
        _, jsx = self.cut({"bg": bad, "clips": [{"src": "p.jpg", "dur": 1, "in": bad, "move": bad}]}, "--frames-only")
        self.assertNotIn('");writeLn("INJECTED")', jsx)

    def test_files_stay_in_the_job_folder(self):
        for name in ("../escaped", "..\\escaped", "/escaped", "C:\\escaped", ".."):
            with self.subTest(name=name):
                self.cut({"name": name}, "--frames-only")
                self.assertEqual(os.listdir(os.path.dirname(self.d)), ["job"])

    def test_loud_sound_gets_a_warning(self):
        self.volume = "20"; out, _ = self.cut({"frames": [0.5]})
        self.assertIn("WARNING: the sound is too hot", out)

    def test_normal_sound_gets_no_warning(self):
        out, _ = self.cut({"frames": [0.5]})
        self.assertIn("sound:", out); self.assertNotIn("WARNING", out)


if __name__ == "__main__":
    unittest.main()
