# prepare validation inputs (osf.io/p6xet); run in ~/af after labels and policy exist
set -e
B=gs://YOUR_BUCKET
python3 analysis.py input.jsonl signals.jsonl policy1b.jsonl labels_A.jsonl labels_B.jsonl --rows-only
python3 validate.py sample rows.jsonl
python3 -c "import json;[print(json.dumps({'cc':r['cc'],'origin':r['origin']})) for r in map(json.loads,open('sample.jsonl'))]" > sample_keys.jsonl
bq load --replace --source_format=NEWLINE_DELIMITED_JSON agentic_fork.v_sample sample_keys.jsonl cc:STRING,origin:STRING
bq query --nouse_legacy_sql --max_rows=0 --destination_table=agentic_fork.v_html --replace "SELECT DISTINCT h.page, h.response_body FROM agentic_fork.html_202611_mobile h JOIN agentic_fork.labels_input l ON h.page=l.page JOIN agentic_fork.v_sample s ON s.cc=l.cc AND s.origin=l.origin" > /dev/null
bq query --nouse_legacy_sql --max_rows=0 --destination_table=agentic_fork.v_tech --replace "SELECT DISTINCT p.page, ARRAY(SELECT DISTINCT t.technology FROM UNNEST(p.technologies) t) AS technologies FROM agentic_fork.pages_202611_mobile p JOIN agentic_fork.v_sample s ON s.cc=p.cc AND s.origin=p.origin" > /dev/null
for t in v_html v_tech; do gsutil -q rm -f $B/$t-*.json || true; bq extract --destination_format=NEWLINE_DELIMITED_JSON agentic_fork.$t "$B/$t-*.json" > /dev/null; done
gsutil -q cat $B/v_html-*.json > html.jsonl; gsutil -q cat $B/v_tech-*.json > tech.jsonl
python3 validate.py build sample.jsonl input.jsonl html.jsonl hosts.jsonl sweep1b.jsonl
python3 -c "import json;r=[json.loads(l) for l in open('vreq.jsonl')];print(len(r),sum(x['html_cut'] for x in r),sum(len(x['text']) for x in r)//len(r))"
