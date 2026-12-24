#!/usr/bin/env bash
# Publie le contenu du dossier pub/ sur la branche « data » (un seul commit, réécrit à chaque fois).
set -euo pipefail
cd pub
rm -f _irve_*.csv
git init -q -b data
git add -A
git -c user.name="github-actions[bot]" -c user.email="41898282+github-actions[bot]@users.noreply.github.com" commit -q -m "Données du $(date -u +'%Y-%m-%d %H:%M UTC')"
git push -q -f "https://x-access-token:${GITHUB_TOKEN}@github.com/${GITHUB_REPOSITORY}.git" data
