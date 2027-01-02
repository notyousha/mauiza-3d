# bash bl.sh LANG FROM TO STEP SCALE SPP : a tiny look on the laptop
B=/c/Users/yoush/AppData/Local/Temp/claude/s/104099777522/scratchpad/bl/blender-4.5.3-windows-x64/blender.exe
timeout ${TO:-112} $B -b --python-exit-code 1 -P film.py -- "$@" 2>&1 | grep -vE "^Fra|^ ?Time|^Saved|^Blender|^$" | tail -12
