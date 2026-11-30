#!/usr/bin/env bash
set -uo pipefail
cd "$(dirname "$0")"
id=${1:-}
[[ -z $id && -f /tmp/pod.env ]] && id=$(awk 'NR==1{print $1}' /tmp/pod.env)
[[ -z $id && -f /tmp/pod.id ]] && id=$(cat /tmp/pod.id)
if [[ -z $id ]]; then
  list=$(runpodctl pod list -o json 2>/dev/null | python3 -c '
import json,sys
try: P=json.load(sys.stdin)
except Exception: sys.exit(0)
P=P if isinstance(P,list) else P.get("pods",[])
for x in P:
    if x.get("name","").startswith("rotn") and x.get("desiredStatus")=="RUNNING": print(x.get("id"))
' 2>/dev/null)
  n=$(grep -c . <<<"$list")
  case $n in
    1) id=$list;;
    0) echo 'no running rotn pod - run create.sh' >&2; exit 1;;
    *) echo "more than one running pod, pass an id:" >&2; printf '  %s\n' "$list" >&2; exit 1;;
  esac
fi
echo "target $id"; echo "$id" > /tmp/pod.id
for i in $(seq 1 40); do
  bash v2.sh GET "/pods/$id" > /tmp/pod.json
  m=$(python3 - <<'PY'
import json
p=json.load(open("/tmp/pod.json"))
e=[x for x in (p.get("runtime") or {}).get("ports",[]) if x.get("private")==22]
if e: print(e[0]["ip"], e[0]["public"])
PY
)
  [[ -n $m ]] && { echo "$id $m" > /tmp/pod.env; echo "SSH $m"; nohup bash prune-weekly.sh > /tmp/prune.log 2>&1 & echo "prune bg"; exit 0; }
  sleep 10
done
echo 'no ssh mapping' >&2; exit 1
