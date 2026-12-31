# bash get.sh RUN : frames from GitHub into out/
cd ~/mauiza-witr; rm -rf dl; gh run download $1 -D dl && for f in dl/*/*.png dl/*/*.blend; do [ -f "$f" ] && cp "$f" out/; done; ls dl | head -40; rm -rf dl
