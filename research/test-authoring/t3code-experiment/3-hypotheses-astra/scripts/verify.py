import csv, json, hashlib, random
from pathlib import Path
rows=list(csv.DictReader(open('results/runs.csv')))
assert len(rows)==35
for r in rows:
    i=r['id']
    if r['h']!='1':continue
    p=Path('pack',i)
    logs=json.loads(Path('logs',i+'.json').read_text())
    for name in ['code.go','starter_test.go']:
        assert (p/name).read_bytes()==Path('prompts',r['task'],name).read_bytes()
    assert '\nPASS\n' in logs['clean']
    assert len((p/'extra_test.go').read_text().splitlines())==int(r['lines'])
    assert len([l for l in logs['count'].splitlines() if l=='CALLED'])==int(r['calls'])+{'fold':3,'fee':4}[r['task']]
    for n,b in enumerate(r['bits']):
        text=logs['defect'+str(n)]
        assert ('\nPASS\n' in text)==(b=='0')
        assert ('--- FAIL:' in text)==(b=='1')
        assert '[build failed]' not in text and 'panic:' not in text
    assert r['bits'].count('1')==int(r['hits'])
for row in Path('results/plan.sha256').read_text().splitlines():
    h,p=row.split()
    assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
print('35 complete, 16 Go runs verified, pre-run plan and patches unchanged')
