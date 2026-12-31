# bash wait.sh RUN SECONDS : waits, then says how it went
for i in $(seq $(($2/8))); do [ "$(gh run view $1 --json status -q .status)" = completed ] && break; sleep 8; done; gh run view $1 --json status,conclusion -q '[.status,.conclusion]|join(" ")'
