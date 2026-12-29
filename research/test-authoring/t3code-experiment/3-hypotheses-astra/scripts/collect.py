import csv,json,sys
from pathlib import Path
from grades import rows,judges,key
db={}
for l in Path('results/full.out').read_text().splitlines():
    if not l[:1].isdigit():continue
    i,t,calls,lines,tests,bits,hits=l.split()
    db[i]=dict(calls=calls,lines=lines,tests=tests,bits=bits,hits=hits)
with open('results/runs.csv','w') as f:
    out=csv.DictWriter(f,fieldnames='id model task h arm executed status raw tests lines calls bits hits judge_opus judge_neon fp_opus fp_neon'.split())
    out.writeheader()
    for r in rows + [dict(id='judge1',model='opus',task='grade'),dict(id='judge2',model='neon',task='grade'),dict(id='rules',model='opus',task='review')]:
        i=r['id']
        status=json.load(open('results/status/'+i+'.json'))
        r.update(executed=status['executedModel'],status=status['status'],raw='pack/'+i+'/answer.md')
        assert Path(r['raw']).exists() and status['status']=='completed'
        if i in key:
            j,k=[g[key[i]] for g in judges]
            r.update(judge_opus=j['pass'],judge_neon=k['pass'],fp_opus=j['false_positive'],fp_neon=k['false_positive'])
        elif i.isdigit():
            r.update(db[i])
        out.writerow(r)
for a in 'ABCDE':
    batch=[db[r['id']] for r in rows if r['h']=='1' and r['arm']==a]
    print(a,[sum(int(b[k]) for b in batch) for k in ('calls','lines','tests','hits')])
