#!/usr/bin/env bash
# Puts out/<job>/ on a branch of its own, r/<job>. One commit without a history: nothing has to be downloaded first and
# jobs that finish at the same moment cannot get in each other's way. (One common branch for all had grown to 3.5 GB.)
set -e; job="$1"; root="$PWD"; src="$root/out/$job"
id="$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1])).get("id") or 0)' "$root/jobs/$job.json" 2>/dev/null || echo 0)"
[ -f "$src/job.json" ] || { mkdir -p "$src"; echo "{\"name\": \"$job\", \"id\": \"$id\", \"exit\": 99, \"files\": []}" > "$src/job.json"; }
url="${REMOTE:-https://x-access-token:${GH_TOKEN}@github.com/${GITHUB_REPOSITORY}.git}"; cd "$(mktemp -d)"
git init -q; git config user.name build; git config user.email build@example.invalid; git config core.autocrlf false
cp -r "$src" "$job"; git add -A; git commit -q -m "result: $job #$id"
for i in 1 2 3 4 5 6 7 8; do
  # the same job may have been sent again meanwhile: the newer result stays
  if git fetch -q --depth 1 --filter=tree:0 "$url" "refs/heads/r/$job" 2>/dev/null; then
    there="$(git log -1 --format=%s FETCH_HEAD | sed -n 's/.*#\([0-9]*\)$/\1/p')"; if [ "${there:-0}" -gt "$id" ]; then echo "a newer result is there already"; exit 0; fi
  fi
  if git push -q -f "$url" "HEAD:refs/heads/r/$job"; then echo "kept $job"; exit 0; fi
  sleep $((RANDOM % 6 + 2))
done
echo "::warning::the result of $job could not be kept" # cloud.py tells the sender after a while; no red run, because each one sends a mail
