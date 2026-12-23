"""Runs one job: jobs/<name>.json = {"script": "design/blender/....py", "args": [...], "pip": [...]}. Everything the script
writes or changes goes to out/<name>/ with its path; out/<name>/job.json says how it went, log.txt holds the messages."""
import json, os, re, shutil, subprocess, sys, time, hashlib
name = sys.argv[1]; assert re.fullmatch(r"[a-z0-9-]+", name)
job = json.load(open(f"jobs/{name}.json", encoding="utf-8")); script = job["script"]
assert re.fullmatch(r"design/blender/[\w/.-]+\.py", script) and ".." not in script
def state():
    r = {}
    for base in ("design", "js"):
        for d, _, fs in os.walk(base):
            if "__pycache__" in d: continue
            for f in fs: p = os.path.join(d, f).replace("\\", "/"); r[p] = hashlib.md5(open(p, "rb").read()).hexdigest()
    return r
out = f"out/{name}"; shutil.rmtree(out, ignore_errors=True); os.makedirs(out); before = state(); t = time.time()
cmd = [os.environ.get("BLENDER", "blender"), "--background", "--factory-startup", "--python-exit-code", "1", "--python", script, "--"] + [str(a) for a in job.get("args", [])]
with open(f"{out}/log.txt", "w", encoding="utf-8", errors="replace") as log:
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    for line in p.stdout: log.write(line); print(line, end="", flush=True)
    code = p.wait()
changed = [k for k, v in state().items() if before.get(k) != v]
for f in changed: os.makedirs(os.path.dirname(f"{out}/files/{f}"), exist_ok=True); shutil.copy2(f, f"{out}/files/{f}")
json.dump({"name": name, "id": job.get("id"), "exit": code, "seconds": round(time.time() - t), "files": changed}, open(f"{out}/job.json", "w"), indent=1)
print(f"exit code {code}, {len(changed)} files, {time.time() - t:.0f} s")
if code: print(f"::warning::the script ended with exit code {code}") # the sender reads the code from job.json; the run itself stays green, so that no failure mail goes out
