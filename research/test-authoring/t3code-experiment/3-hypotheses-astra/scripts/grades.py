import json,csv,random
from pathlib import Path
key={v:k for k,v in json.load(open('results/blind.json')).items()}
judges=[json.load(open(f'pack/judge{n}/answer.md')) for n in [1,2]]
for j in judges:assert set(j)==set(key.values())
rows=list(csv.DictReader(open('results/key.csv')))
for r in rows:
    i=r['id']
    if i not in key:continue
    scores=[j[key[i]] for j in judges]
    print(i,r['task'],r['model'],r['arm'],[[s['pass'],s['false_positive']] for s in scores],scores[0]['note'])
print('audit',random.Random(202612291).sample([r['id'] for r in rows],12))
