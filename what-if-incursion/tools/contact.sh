#!/bin/bash
# contact sheet of every beat, 4 browsers in parallel: tools/contact.sh out_dir sheet.jpg
set -e; cd "$(dirname "$0")/.."; out=$1; mkdir -p "$out"; PY=${PY:-python3}
for k in 0 1 2 3; do node tools/stills.js "$out" "@$k/4" & done; wait
$PY - "$out" <<'P'
import json,glob,sys
d=sys.argv[1]; m=sorted((x for f in glob.glob(d+'/part*.json') for x in json.load(open(f))),key=lambda x:x['i']); json.dump(m,open(d+'/beats.json','w'))
P
$PY tools/sheet.py "$out" "$2"
