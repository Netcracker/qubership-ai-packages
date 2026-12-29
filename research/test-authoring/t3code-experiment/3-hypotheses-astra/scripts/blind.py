from pathlib import Path
import random,json,csv,re
r=random.Random(2912)
data={}
key={}
rows=[x for x in csv.DictReader(open('results/key.csv')) if x['h']!='1']
r.shuffle(rows)
for row in rows:
    i=row['id']
    tag='X'+str(r.randrange(10000,99999))
    key[tag]=i
    s=Path('pack',i,'answer.md').read_text()
    s=re.sub(r'/home/[^ ]+/pack/[0-9]+','<dir>',s)
    data[tag]=dict(task=row['task'],text=s)
Path('results/blind.json').write_text(json.dumps(key))
for j in ['judge1','judge2']:
    p=Path('pack',j)
    p.mkdir(exist_ok=True)
    (p/'TASK.md').write_bytes(Path('prompts/judge.txt').read_bytes())
    (p/'reports.json').write_text(json.dumps(data if j=='judge1' else dict(reversed(list(data.items()))),ensure_ascii=False,indent=2))
