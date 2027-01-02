# bash words.sh RUN : the words of both films into dl/caps-en, dl/caps-ar
for l in en ar; do (rm -rf dl/n-$l; gh run download $1 -R notyousha/mauiza-3d -n caps-$l -D dl/n-$l && rm -rf dl/caps-$l && mv dl/n-$l dl/caps-$l; ls dl/caps-$l | wc -l) & done; wait
