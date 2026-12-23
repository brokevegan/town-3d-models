"""Prints list=[...]: the jobs of the last commit, from bundle.zip (bundle-jobs.json) or from new files in jobs/."""
import subprocess, json, os, re
run = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True)
since = os.environ.get("BEFORE", "") # (what was there before this push: a push can bring several commits)
if not re.fullmatch(r"[0-9a-f]{40}", since) or run("cat-file", "-e", since + "^{commit}").returncode: since = "HEAD~1"
diff = run("diff", "--name-only", "--diff-filter=AM", since, "HEAD").stdout.split()
if os.path.exists("bundle.zip") and ("bundle.zip" in diff or not diff): names = json.load(open("bundle-jobs.json"))
else: names = [os.path.basename(p)[:-5] for p in diff if re.fullmatch(r"jobs/[a-z0-9-]+\.json", p)]
print("list=" + json.dumps([n for n in names if re.fullmatch(r"[a-z0-9-]+", n)]))
