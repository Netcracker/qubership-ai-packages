"""Secondary measure. Record distinct observed inputs, independent of how many times a test calls Fee."""
import csv,json,subprocess,os
from pathlib import Path
assert os.environ['SAFERE_MACHINE_RUN_CONTEXT']
data={}
for r in csv.DictReader(open('results/key.csv')):
    if r['task']!='fee': continue
    i=r['id']
    d=Path('work',i)
    src=Path('prompts/fee/code.go').read_text().replace('if express {','if express && !(member && items >= 20) {')
    (d/'code.go').write_text(src.replace('int {','int {\n println("INPUT",items,member,express,remote)'))
    out=subprocess.check_output(['go','test','-v','-count=1'],cwd=d,stderr=subprocess.STDOUT,text=True)
    Path('logs',i+'.points.txt').write_text(out)
    points=[l[6:] for l in out.splitlines() if l.startswith('INPUT ')]
    data[i]=sorted(set(points))
    print(i,len(points),len(data[i]))
for a,b in [('2746','2213'),('4585','2180'),('5440','9588'),('5334','9234')]:
    left,right=set(data[a]),set(data[b])
    print(a,b,'A only',len(left-right),'B only',len(right-left),'both',len(left&right))
Path('logs/points.json').write_text(json.dumps(data,indent=2))
