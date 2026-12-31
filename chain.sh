# bash chain.sh SHEET 'JOBS JSON' name ... : make the men, store them, draw the frames
set -e; O=$1; J=$2; shift 2
new() { sleep 6; gh run list -w $1 --limit 1 --json databaseId -q '.[0].databaseId'; }
gh workflow run people.yml -f seeds='[1,2,3,4,5,6,7,8]' >/dev/null; P=$(new people.yml); echo people $P; bash wait.sh $P 1200; bash get.sh $P
gh release upload men out/man?.blend --clobber
gh workflow run render.yml -f jobs="$J" -f scale=${SC:-60} -f samples=${SP:-48} >/dev/null; R=$(new render.yml); echo render $R; bash wait.sh $R 1500; bash sheet.sh $R $O "$@"; ls -la out/$O
