"""Beats and cuts measured against sounds and videos where the right answer is known."""
import json, os, tempfile, unittest
import helpers, analyze


class Beats(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.d = t.name

    def test_beats_are_on_time(self):
        for bpm, first in ((90, 0.0), (100, 0.35), (120, 0.0), (140, 0.2)):
            with self.subTest(bpm=bpm):
                p = os.path.join(self.d, f"{bpm}.wav"); helpers.clicks(p, bpm, first=first)
                a = analyze.analyze_audio(p); per = 60 / bpm
                self.assertAlmostEqual(a["bpm"], bpm, delta=1)
                off = sorted(abs((b - first + per / 2) % per - per / 2) for b in a["beats"][1:-1])
                self.assertLess(off[len(off) // 2], 0.025, "beats are heard early or late")

    def test_silence_does_not_crash(self):
        p = os.path.join(self.d, "s.wav"); helpers.ffmpeg("-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "4", p)
        analyze.analyze_audio(p)

    def test_cuts_are_found_and_on_the_beat(self):
        a, v, o = (os.path.join(self.d, x) for x in ("c.wav", "v.mp4", "out"))
        helpers.clicks(a, 120, seconds=8); helpers.colour_video(v, [2, 1, 1.5, 1.5, 2], a)
        code, out = helpers.run("analyze.py", v, "--out", o); self.assertEqual(code, 0, out)
        r = json.load(open(os.path.join(o, "analysis.json"), encoding="utf-8"))
        self.assertEqual(len(r["cuts"]), 4, r["cuts"])
        for got, want in zip(r["cuts"], (2, 3, 4.5, 6)):
            self.assertAlmostEqual(got, want, delta=0.05)
        self.assertRegex(out, r'"cuts_on_beat_pct": 100')


if __name__ == "__main__":
    unittest.main()
