#!/usr/bin/env bash
# Puts out/<job>/ on the branch "results" (several jobs may do this at the same moment, so it tries again).
set -e; job="$1"; src="$PWD/out/$job"; [ -f "$src/job.json" ] || { mkdir -p "$src"; echo "{\"name\": \"$job\", \"exit\": 99, \"files\": []}" > "$src/job.json"; }
url="${REMOTE:-https://x-access-token:${GH_TOKEN}@github.com/${GITHUB_REPOSITORY}.git}"; tmp="$(mktemp -d)"
for i in 1 2 3 4 5 6 7 8; do
  cd "$tmp"; rm -rf r
  if ! git clone -q --depth 1 -b results "$url" r 2>/dev/null; then git init -q -b results r; git -C r remote add origin "$url"; fi
  cd r; git config user.name build; git config user.email build@example.invalid; git config core.autocrlf false
  rm -rf "$job"; cp -r "$src" "$job"; git add -A "$job"; git commit -q -m "result: $job" || true
  if git push -q origin results; then echo "kept $job"; exit 0; fi
  sleep $((RANDOM % 6 + 2))
done
exit 1
