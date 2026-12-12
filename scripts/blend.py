"""Run a Blender scene script headless and show only what matters.
    python -I blend.py scene.py [script args...]
Finds Blender 5.x (see apps.py), runs it with --factory-startup so user add-ons and prefs
never change a render, prints the script's own output and any Python traceback, and exits non-zero on error."""
import os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import apps

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    script = os.path.abspath(sys.argv[1])
    cmd = [apps.find("blender"), "-b", "--factory-startup", "--python-exit-code", "1", "--python", script, "--"] + sys.argv[2:]
    t = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    noise = ("Fra:", "Blender quit", "Read prefs", "Warning: ", "WARNING CUEW", "WARNING HIPEW", "| Info", "Color management")
    for line in (p.stdout + p.stderr).splitlines():
        if line.strip() and not any(n in line for n in noise): print(line)
    print("blend.py: exit %d in %.1f s" % (p.returncode, time.time() - t))
    sys.exit(p.returncode)
