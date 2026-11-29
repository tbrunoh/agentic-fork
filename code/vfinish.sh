# rescore the validation after the Opus batch and the DeepSeek run and refresh outputs (osf.io/p6xet)
set -e
python3 vbatch.py collect
python3 validate_score.py rows.jsonl sample.jsonl input.jsonl
python3 rg.py || true
python3 -c "import json,glob;[print(json.dumps({'name':f,'body':open(f).read()})) for f in sorted(glob.glob('results*.json'))+['descriptives.json','validation.json','rg.json']]" > outputs.jsonl
bq load --replace --source_format=NEWLINE_DELIMITED_JSON agentic_fork.outputs outputs.jsonl name:STRING,body:STRING > /dev/null
gsutil -q cp raw_v_claude*.jsonl raw_v_deepseek*.jsonl validation.json rg.json gs://YOUR_BUCKET/run1129/
echo VFINISH_DONE
