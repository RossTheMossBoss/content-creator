"""Finding apps and graphics cards safely, music notation, and the files that get shared."""
import importlib, os, re, shutil, sys, tempfile, types, unittest
from unittest import mock
import helpers, apps, song

TEXT = (".md", ".py", ".jsx", ".json", ".yml")


def files():
    for r, d, fs in os.walk(helpers.ROOT):
        d[:] = [x for x in d if x not in (".git", "__pycache__")]
        for f in fs:
            if f.endswith(TEXT) or f == "LICENSE":
                p = os.path.join(r, f); yield os.path.relpath(p, helpers.ROOT).replace("\\", "/"), open(p, encoding="utf-8").read()


class Apps(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.d = os.path.realpath(t.name)
        old = os.getcwd(); os.chdir(self.d); self.addCleanup(os.chdir, old)
        p = mock.patch.dict(apps.APPS, {"fakecraft": ("FAKECRAFT_CLI", "FakeCraft", "testing", "https://example.com")}); p.start(); self.addCleanup(p.stop)

    def program(self, folder):
        os.makedirs(folder, exist_ok=True)
        p = os.path.join(folder, "fakecraft-cli" + (".exe" if os.name == "nt" else "")); open(p, "w").write("x"); os.chmod(p, 0o755)
        return p

    def test_a_program_next_to_the_media_is_ignored(self):
        self.program(self.d)
        env = {k: v for k, v in os.environ.items() if k.upper() != "NODEFAULTCURRENTDIRECTORYINEXEPATH"}
        for path in (env.get("PATH", ""), "." + os.pathsep + env.get("PATH", ""), self.d):
            with self.subTest(path=path[:20]), mock.patch.dict(os.environ, {**env, "PATH": path}, clear=True):
                self.assertIsNone(apps.locate("fakecraft"))

    def test_an_installed_program_is_found(self):
        p = self.program(os.path.join(self.d, "bin"))
        with mock.patch.dict(os.environ, {"PATH": os.path.dirname(p)}):
            self.assertEqual(os.path.normcase(apps.locate("fakecraft")), os.path.normcase(p))
        with mock.patch.dict(os.environ, {"FAKECRAFT_CLI": p}):
            self.assertEqual(apps.locate("fakecraft"), p)

    def test_a_missing_app_says_where_to_get_it(self):
        with self.assertRaises(SystemExit) as e:
            apps.find("fakecraft")
        self.assertIn("https://example.com", str(e.exception))


class GraphicsCard(unittest.TestCase):
    """blendkit.use_gpu with a stand-in for Blender that has one kind of card."""
    def device(self, kind):
        prefs = types.SimpleNamespace(devices=[types.SimpleNamespace(type="CPU", use=False)], get_devices=lambda: None, compute_device_type="NONE")
        if kind:
            prefs.devices.append(types.SimpleNamespace(type=kind, use=False))
        cycles = types.SimpleNamespace(device="CPU")
        bpy = types.ModuleType("bpy")
        bpy.context = types.SimpleNamespace(scene=types.SimpleNamespace(cycles=cycles),
                                            preferences=types.SimpleNamespace(addons={"cycles": types.SimpleNamespace(preferences=prefs)}))
        mu = types.ModuleType("mathutils"); mu.__getattr__ = lambda name: object
        with mock.patch.dict(sys.modules, {"bpy": bpy, "mathutils": mu}), mock.patch("builtins.print"):
            sys.modules.pop("blendkit", None); importlib.import_module("blendkit").use_gpu(); sys.modules.pop("blendkit", None)
        return prefs.compute_device_type, cycles.device

    def test_every_brand_is_used(self):
        for k in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
            with self.subTest(card=k):
                self.assertEqual(self.device(k), (k, "GPU"))

    def test_no_card_means_cpu(self):
        self.assertEqual(self.device(None)[1], "CPU")


class Notes(unittest.TestCase):
    def test_notes_and_chords(self):
        for n, want in (("C4", [60]), ("F#3", [54]), ("Bb2", [46]), ("kick", [36]), ("Am", [69, 72, 76]), ("C@3", [48, 52, 55]),
                        ("G7@3", [55, 59, 62, 65]), (["C4", "E4"], [60, 64]), (61, [61])):
            self.assertEqual(song.to_pitches(n), want, n)
        self.assertLess(song.to_pitches("C/E")[0], 60)

    def test_a_wrong_note_is_reported(self):
        with self.assertRaises(ValueError):
            song.to_pitches("H9")


class SharedFiles(unittest.TestCase):
    def test_version(self):
        s = open(os.path.join(helpers.ROOT, "CHANGELOG.md"), encoding="utf-8").read()
        heads = re.findall(r"(?m)^## (.*)$", s)
        for h in heads:
            self.assertRegex(h, r"^\d+\.\d+\.\d+ \(\d{1,2} [A-Z][a-z]+ \d{4}\)$")
        nums = [tuple(map(int, h.split()[0].split("."))) for h in heads]
        self.assertEqual(nums, sorted(set(nums), reverse=True), "newest version first, each one once")
        self.assertEqual(apps.version(), heads[0].split()[0])

    def test_skill_header(self):
        s = open(os.path.join(helpers.ROOT, "SKILL.md"), encoding="utf-8").read()
        head = re.match(r"---\n(.*?)\n---\n", s, re.S)[1]
        self.assertRegex(head, r"(?m)^name: content-creator$")
        self.assertLessEqual(len(re.search(r"(?ms)^description: (.*?)(?=^\w+:|\Z)", head)[1]), 1024)

    def test_links_work(self):
        for f, s in files():
            for l in re.findall(r"\]\((?!http|#|mailto)([^)\s#<]+)", s) if f.endswith(".md") else ():
                if "YYYY" not in l:
                    self.assertTrue(os.path.exists(os.path.join(helpers.ROOT, os.path.dirname(f), l)), f"{f} -> {l}")

    def test_nothing_private_or_hidden(self):
        for f, s in files():
            self.assertFalse(re.search(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", s), f"e-mail address in {f}")
            self.assertFalse(re.search(r"(?i)[a-z]:[\\/]+users[\\/]+(?!<|you\b|name\b)\w", s), f"someone's folder in {f}")
            self.assertFalse(re.search(r"gh[pousr]_\w{20}|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{20}|BEGIN [A-Z ]*PRIVATE KEY", s), f"key in {f}")
            self.assertFalse(re.search("[\u200b-\u200f\u202a-\u202e\u2060-\u2064\U000e0000-\U000e007f]", s), f"hidden characters in {f}")

    def test_guides_do_not_switch_off_protections(self):
        for f, s in files():
            if f.endswith(".md"):
                self.assertNotRegex(s, r"createPolicy\(|\(0, ?eval\)", f)


if __name__ == "__main__":
    unittest.main()
