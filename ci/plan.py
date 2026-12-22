"""Prints list=[...]: the jobs of the last commit, from bundle.zip (bundle-jobs.json) or from new files in jobs/."""
import subprocess, json, os, re
diff = subprocess.run(["git", "diff", "--name-only", "--diff-filter=AM", "HEAD~1", "HEAD"], capture_output=True, text=True).stdout.split()
if os.path.exists("bundle.zip") and ("bundle.zip" in diff or not diff): names = json.load(open("bundle-jobs.json"))
else: names = [os.path.basename(p)[:-5] for p in diff if re.fullmatch(r"jobs/[a-z0-9-]+\.json", p)]
print("list=" + json.dumps([n for n in names if re.fullmatch(r"[a-z0-9-]+", n)]))
