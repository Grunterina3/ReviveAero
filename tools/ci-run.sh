#!/bin/bash
# Run a command for CI; on failure, also report the end of its output as a
# GitHub annotation (annotations are readable without signing in).
#   tools/ci-run.sh "what this is" command args...
label=$1; shift
log=$(mktemp)
"$@" 2>&1 | tee "$log"
status=${PIPESTATUS[0]}
if [ "$status" -ne 0 ]; then
    m=$( { grep -iE "trying to overwrite|dpkg: error|^E: |error:|Error:" "$log" | head -15; echo "--- last lines ---"; tail -25 "$log"; } ); m=${m//'%'/'%25'}; m=${m//$'\r'/}; m=${m//$'\n'/'%0A'}
    echo "::error title=$label failed (exit $status)::$m"
fi
rm -f "$log"
exit "$status"
