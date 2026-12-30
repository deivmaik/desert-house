#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ ! -e release ]; then ln -s ../../outputs release; fi
if [ ! -e loam.jpg ]; then ln -s ../loam.jpg loam.jpg; fi
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
PYTHON="${PYTHON:-python3}"
blender_batch(){
 "$BLENDER" -b --factory-startup -t 8 --python-exit-code 1 "$@"
}
blender_batch -P build.py -- export
blender_batch -P check.py
for script in sections.py beyond.py grades.py; do
 blender_batch house.blend -P "$script"
done
"$PYTHON" drawings.py
"$PYTHON" overlaps.py
node validate.cjs
node pack.cjs
node browser.cjs
