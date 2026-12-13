"""Shared by the tests: paths, a throwaway memory folder, and small generated sounds and videos."""
import os, subprocess, sys, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
sys.path.insert(0, SCRIPTS)
sys.dont_write_bytecode = True


def run(script, *args, cwd=None, env=None, timeout=600):
    """Run one of the skill's scripts the way Claude does. Returns (exit code, everything it printed)."""
    r = subprocess.run([sys.executable, "-I", "-B", os.path.join(SCRIPTS, script), *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", cwd=cwd, env={**os.environ, "PYTHONIOENCODING": "utf-8", **(env or {})}, timeout=timeout)
    return r.returncode, r.stdout + r.stderr


def ffmpeg(*args):
    import imageio_ffmpeg
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", *args], check=True)


def clicks(path, bpm, seconds=16, first=0.0, sr=44100):
    """A click on every beat: the one sound whose beats are known exactly."""
    import numpy as np
    y = np.zeros(int(seconds * sr)); n = int(0.04 * sr); t = np.arange(n) / sr
    hit = np.sin(2 * np.pi * 900 * t) * np.exp(-t / 0.008) * 0.8
    k = first
    while k < seconds - 0.05:
        i = int(round(k * sr)); y[i:i + n] += hit; k += 60 / bpm
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((y * 32767).astype("<i2").tobytes())


def colour_video(path, lengths, audio=None):
    """Solid colours one after another, so the cuts are at known times."""
    cols = ["red", "blue", "white", "green", "black", "yellow"]
    a = []
    for i, d in enumerate(lengths):
        a += ["-f", "lavfi", "-i", f"color=c={cols[i % 6]}:s=180x320:r=30:d={d}"]
    n = len(lengths); chain = "".join(f"[{i}:v]" for i in range(n)) + f"concat=n={n}:v=1[v]"
    if audio:
        a += ["-i", audio]
    ffmpeg(*a, "-filter_complex", chain, "-map", "[v]", *(["-map", f"{n}:a", "-shortest"] if audio else []), "-pix_fmt", "yuv420p", path)
