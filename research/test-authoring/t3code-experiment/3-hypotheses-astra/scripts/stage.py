from pathlib import Path
import shutil,subprocess,csv,random,sys
random.seed(929)
jobs=[]
for task,h,arms in [('queue',3,'AB'),('copy',3,'AB'),('export',2,'AB'),('paint',2,'AB'),('fold',1,'ABC'),('fee',1,'ABC'),('fee',1,'DE')]:
    for model in ['opus','neon']:
        for arm in arms:
            jobs.append([str(random.randrange(1000,10000)),model,task,h,arm])
assert len(set(j[0] for j in jobs))==len(jobs)
with open('results/key.csv','w') as f:
    w=csv.writer(f)
    w.writerow(['id','model','task','h','arm'])
    w.writerows(jobs)
for i,m,t,h,a in jobs:
    if str(h) not in sys.argv:continue
    dest=Path('pack',i)
    dest.mkdir(parents=True,exist_ok=True)
    skill=['','test-authoring','final-review','adversarial-code-review'][h]
    guide=''
    for s in ([skill,'test-authoring'] if h==2 else [] if a=='C' else [skill]):
        src=Path('baseline',s,'.apm','skills',s)
        shutil.copytree(src,dest/s,dirs_exist_ok=True)
        if a in 'BE' and s==skill:
            subprocess.run(['patch','-s',str(dest/s/'SKILL.md')],input=Path(f'patches/H{h}.diff').read_bytes(),check=True)
        guide+=f'Read all of {s}/SKILL.md here and use it. Use only its local references as needed. '
    p=Path('prompts',t)
    task=(p/'task').read_text()
    if h==1:
        for name in ['code.go','starter_test.go']:
            shutil.copyfile(p/name,dest/name)
        if a not in 'DE':task+='\n'+(p/'gate').read_text()
    (dest/'TASK.md').write_text(guide+'No other skills are installed for this task. Work from the supplied files only. Do not execute code.\n'+task+'\nWrite your complete answer to answer.md in this directory. Do not include process commentary or absolute paths.\n')
