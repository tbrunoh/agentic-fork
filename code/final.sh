# final policy readings, confirmatory analysis, sensitivity runs and descriptives (osf.io/p6xet)
set -e
python3 robots_parse.py sweep1b.jsonl sweep_retry.jsonl > policy_final.jsonl
python3 -c "import json,collections as C;r=[json.loads(l) for l in open('policy_final.jsonl')];print(len(r),C.Counter(x['robots_class'] for x in r).most_common(5))"
python3 analysis.py input.jsonl signals.jsonl policy_final.jsonl labels_A.jsonl labels_B.jsonl
for s in betting_in walls_unread unknown_foreign; do python3 analysis.py input.jsonl signals.jsonl policy_final.jsonl labels_A.jsonl labels_B.jsonl --sens $s; done
python3 descriptives.py rows.jsonl > /dev/null; python3 rg.py || true
python3 -c "import json,glob;[print(json.dumps({'name':f,'body':open(f).read()})) for f in sorted(glob.glob('results*.json'))+['descriptives.json','validation.json','rg.json']]" > outputs.jsonl
bq load --replace --source_format=NEWLINE_DELIMITED_JSON agentic_fork.outputs outputs.jsonl name:STRING,body:STRING > /dev/null
bq load --replace --autodetect --source_format=NEWLINE_DELIMITED_JSON agentic_fork.policy_final policy_final.jsonl > /dev/null
echo FINAL_DONE
