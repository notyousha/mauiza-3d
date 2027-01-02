# bash err.sh RUN : why a job failed
for J in $(gh run view $1 -R notyousha/mauiza-3d --json jobs -q '.jobs[]|select(.conclusion=="failure")|.databaseId' | head -${2:-1}); do gh api --allow-escape-sequences repos/notyousha/mauiza-3d/actions/jobs/$J/logs | tr -d '\033' | grep -E "Error|Traceback|File \"|^.{28} +[a-z_].*=|real|fail" | grep -vE "apt|unpack" | cut -c29-260 | tail -14; done
