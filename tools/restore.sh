#!/usr/bin/env bash
# Récupère dans pub/ les fichiers déjà publiés sur la branche « data », s'il y en a.
set -euo pipefail
mkdir -p pub
if git fetch -q --depth 1 origin data 2>/dev/null; then git archive FETCH_HEAD | tar -x -C pub; fi
ls -la pub
