# extract signals and hosts, parse the corrected sweep, collect labels (osf.io/p6xet)
set -e
B=gs://YOUR_BUCKET
for t in signals_202611_mobile hosts_202611_mobile; do gsutil -q rm -f $B/$t-*.json || true; bq extract --destination_format=NEWLINE_DELIMITED_JSON agentic_fork.$t "$B/$t-*.json" > /dev/null; done
gsutil -q cat $B/signals_202611_mobile-*.json > signals.jsonl; gsutil -q cat $B/hosts_202611_mobile-*.json > hosts.jsonl
wc -l signals.jsonl hosts.jsonl
python3 robots_parse.py sweep1b.jsonl > policy1b.jsonl; wc -l policy1b.jsonl
bq load --replace --autodetect --source_format=NEWLINE_DELIMITED_JSON agentic_fork.policy_pass1b policy1b.jsonl > /dev/null
gsutil -q cp sweep1b.jsonl $B/raw/sweep1b.jsonl
