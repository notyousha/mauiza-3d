# bash go.sh 'JOBS JSON' 'SCALE SAMPLES' : draw on GitHub
python - "$1" "$2" <<'E'
import json,sys,time;json.dump({'jobs':json.loads(sys.argv[1]),'set':sys.argv[2],'at':time.time()},open('job.json','w'))
E
git add -A && git commit -qm "Launch film

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Rb9WZmP4hWvMgPEFQwsk1M" && git push -q origin launch 2>&1 | grep -v remote; sleep 7; gh run list -R notyousha/mauiza-3d -L 1 --json databaseId,status -q '.[0]'
