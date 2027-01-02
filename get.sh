# bash get.sh RUN LANG : every finished part of a run not here yet
mkdir -p dl/$2; for a in $(gh api "repos/notyousha/mauiza-3d/actions/runs/$1/artifacts?per_page=100" -q '.artifacts[].name' | grep "^$2-"); do [ -e dl/$2/.$1-$a ] || { gh run download $1 -R notyousha/mauiza-3d -n $a -D dl/$2 >/dev/null 2>&1 && touch dl/$2/.$1-$a; } & done; wait; find dl/$2 -name '*.jpg' | wc -l
