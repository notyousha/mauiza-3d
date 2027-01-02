# bash pull.sh RUN DIR : all frames of a run into dl/DIR
mkdir -p dl/$2; gh run download $1 -R notyousha/mauiza-3d -D dl/t-$2 && find dl/t-$2 -type f -exec mv -f {} dl/$2/ \; ; rm -rf dl/t-$2; ls dl/$2 | wc -l
