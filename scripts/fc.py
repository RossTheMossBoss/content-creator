"""Run FilmCraft editing steps on a project, passing ids from one step to the next.

Usage:
    python -I fc.py PROJECT.fcproj STEPS.json [--export OUT.mp4] [--format h264] [--preset NAME]

STEPS.json is a list of steps:
    [
      {"id": "file.newSequence", "params": {"name": "Main", "width": 1920, "height": 1080, "fps": 30}},
      {"id": "file.import", "params": {"paths": ["clip1.mp4", "song.wav"]}, "as": "media"},
      {"id": "timeline.place", "params": {"item": "$media.items[0]", "track": "V1", "seconds": 0, "insert": false}},
      {"id": "timeline.place", "params": {"item": "$media.items[1]", "track": "A2", "seconds": 0, "insert": false}}
    ]

- "as": NAME saves the step's result; later params may use "$NAME.key[0].key" (a whole string only).
- Relative paths in file.import "paths", media.replaceFootage "path" and tts "dir" are relative to STEPS.json.
- The project is created when it does not exist, and saved after every step.
- Each step's result is printed as one JSON line. A failing step stops the run (exit 1).
"""

import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import apps

REF = re.compile(r"^\$([A-Za-z_][A-Za-z0-9_]*)((?:\.[A-Za-z_][A-Za-z0-9_]*|\[\d+\])*)$")


def resolve(v, saved):
    if isinstance(v, str):
        m = REF.match(v)
        if m:
            cur = saved[m.group(1)]
            for part in re.findall(r"\.([A-Za-z_][A-Za-z0-9_]*)|\[(\d+)\]", m.group(2)):
                cur = cur[part[0]] if part[0] else cur[int(part[1])]
            return cur
        return v
    if isinstance(v, list):
        return [resolve(x, saved) for x in v]
    if isinstance(v, dict):
        return {k: resolve(x, saved) for k, x in v.items()}
    return v


def absolutize(cid, params, base):
    def ab(p):
        return p if os.path.isabs(p) else os.path.normpath(os.path.join(base, p))
    if cid == "file.import" and "paths" in params:
        params["paths"] = [ab(p) for p in params["paths"]]
    for key in ("path", "dir"):
        if key in params and isinstance(params[key], str) and cid.split(".")[0] in ("media", "tts", "captions", "file"):
            params[key] = ab(params[key])
    return params


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        raise SystemExit(__doc__)
    project, steps_path = os.path.abspath(a[0]), os.path.abspath(a[1])
    base = os.path.dirname(steps_path)
    steps = json.load(open(steps_path, encoding="utf-8"))
    saved = {}
    FILMCRAFT = apps.find("filmcraft")
    for n, step in enumerate(steps, 1):
        cid = step["id"]
        params = absolutize(cid, resolve(step.get("params", {}), saved), base)
        args = [FILMCRAFT, "--compact"]
        args += ["--project", project, "--save"] if os.path.exists(project) else ["--save-as", project]
        args += ["exec", cid, json.dumps(params)]
        r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8")
        out = r.stdout.strip()
        if r.returncode != 0:
            print(json.dumps({"step": n, "id": cid, "ok": False, "error": (r.stderr or out).strip()[-2000:]}))
            raise SystemExit(1)
        try:
            res = json.loads(out.splitlines()[0]) if out else None
        except json.JSONDecodeError:
            res = out
        if step.get("as"):
            saved[step["as"]] = res
        print(json.dumps({"step": n, "id": cid, "ok": True, "result": res})[:1500])
    if "--export" in a:
        out = os.path.abspath(a[a.index("--export") + 1])
        args = [FILMCRAFT, "--project", project, "export", out]
        if "--preset" in a:
            args += ["--preset", a[a.index("--preset") + 1]]
        else:
            args += ["--format", a[a.index("--format") + 1] if "--format" in a else "h264"]
        r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8")
        print(r.stdout.strip()[-1500:])
        if r.returncode != 0:
            print(r.stderr.strip()[-1500:])
            raise SystemExit(1)


if __name__ == "__main__":
    main()
