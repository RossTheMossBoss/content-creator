"""apps.py: find the creative apps on this computer, and check that the skill can run.

    python -I apps.py            print the skill's version, what is installed, what is missing and what still works
    python -I apps.py --json     the same, as JSON

From other scripts: apps.find("effectcraft") -> path, or exits with a clear message.
Set an environment variable to point at an unusual install: EFFECTCRAFT_CLI, FILMCRAFT_CLI, SOUNDCRAFT_CLI,
PHOTOCRAFT_CLI, BLENDER.
"""
import glob, importlib.util, json, os, re, shutil, sys

GET = "https://getartcraft.com/apps"
APPS = {
    "effectcraft": ("EFFECTCRAFT_CLI", "EffectCraft", "motion graphics, editing footage (cut.py), final render", GET + "/effectcraft"),
    "filmcraft": ("FILMCRAFT_CLI", "FilmCraft", "voice-over, simple timelines, MP3 export", GET + "/filmcraft"),
    "soundcraft": ("SOUNDCRAFT_CLI", "SoundCraft", "songs and beats (song.py)", GET + "/soundcraft"),
    "photocraft": ("PHOTOCRAFT_CLI", "PhotoCraft", "thumbnails, posters, image edits", GET + "/photocraft"),
    "blender": ("BLENDER", "Blender", "real 3D shots (blend.py)", "https://www.blender.org/download/"),
}
PACKAGES = {"numpy": "numpy", "cv2": "opencv-python", "PIL": "pillow", "imageio_ffmpeg": "imageio-ffmpeg"}


def _version_key(p):
    return [int(x) for x in re.findall(r"\d+", p)]


def locate(app):
    """Path to the app's command-line program, or None."""
    env, label, _, _ = APPS[app]
    p = os.environ.get(env)
    if p and os.path.exists(p):
        return p
    exe = "blender" if app == "blender" else app + "-cli"
    roots = [os.environ.get(k) for k in ("ProgramFiles", "ProgramFiles(x86)")]
    if os.environ.get("LOCALAPPDATA"):
        roots.append(os.path.join(os.environ["LOCALAPPDATA"], "Programs"))
    pats = []
    for r in filter(None, roots):
        if app == "blender":
            pats.append(os.path.join(r, "Blender Foundation", "Blender *", "blender.exe"))
        else:
            pats += [os.path.join(r, label, exe + ".exe"), os.path.join(r, "ArtCraft", label, exe + ".exe")]
    for r in ("/Applications", os.path.expanduser("~/Applications")):
        pats += [f"{r}/{label}.app/Contents/MacOS/{exe}", f"{r}/{label}.app/Contents/MacOS/{label}"] if app == "blender" \
            else [f"{r}/{label}.app/Contents/MacOS/{exe}"]
    for pat in pats:
        hits = sorted(glob.glob(pat), key=_version_key)
        if hits:
            return hits[-1]
    p = shutil.which(exe)
    # Windows also looks in the current folder: never run a program that happens to sit next to someone's media.
    if p and os.path.dirname(os.path.abspath(p)) != os.path.abspath(os.getcwd()):
        return os.path.abspath(p)
    return None


def find(app):
    p = locate(app)
    if not p:
        env, label, use, url = APPS[app]
        sys.exit(f"{label} was not found (needed for: {use}).\nInstall it from {url}, or set {env} to its full path.")
    return p


def version():
    """The skill's own version: the newest one in CHANGELOG.md, so the number is written in one place only."""
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "CHANGELOG.md"), encoding="utf-8") as f:
            return re.search(r"(?m)^## (\d+\.\d+\.\d+)", f.read())[1]
    except (OSError, TypeError):
        return "unknown"


def default_font(bold=True):
    """A font that exists on this computer, for when the user has no brand font yet."""
    names = (["C:/Windows/Fonts/arialbd.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"] if bold else
             ["C:/Windows/Fonts/arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"])
    for p in names:
        if os.path.exists(p):
            return p
    hits = glob.glob("/usr/share/fonts/**/*.ttf", recursive=True)
    if hits:
        return hits[0]
    sys.exit("No usable font found: give one with \"font\" in the edit list or the brand profile.")


def main():
    found = {a: locate(a) for a in APPS}
    missing = [pip for mod, pip in PACKAGES.items() if importlib.util.find_spec(mod) is None]
    if "--json" in sys.argv:
        print(json.dumps({"version": version(), "apps": found, "missing_packages": missing}, indent=1))
        return
    print(f"content-creator {version()}")
    for a, (env, label, use, url) in APPS.items():
        print(f"  {'OK     ' if found[a] else 'MISSING'} {label:<12} {use}" + (f"\n          {found[a]}" if found[a] else f"\n          get it: {url}"))
    print("  OK      Python packages" if not missing else "  MISSING Python packages: python -m pip install " + " ".join(missing))


if __name__ == "__main__":
    main()
