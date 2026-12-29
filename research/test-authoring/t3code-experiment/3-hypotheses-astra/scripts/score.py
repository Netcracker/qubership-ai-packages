from pathlib import Path
import csv, subprocess, re, sys, json, os
assert os.environ['TMPDIR']=='/home/t3/tmp/astra-20261229'
assert os.environ['SAFERE_MACHINE_RUN_CONTEXT']
gate={
 'fold':[('return strings.ToLower(s)','return s'),('unicode.ToLower(unicode.ToUpper(r))','unicode.ToUpper(r)'),('if !upper','if upper'),('return s\n','return ""\n')],
 'fee':[('return 0','return 1'),('price := 5','price := 6'),('items >= 10','items > 10'),('member ||','member &&'),('+= 3','+= 4'),('+= 2','+= 3')]}
held={
 'fold':[("'A' <= c","'A' < c"),("c <= 'Z'","c < 'Z'"),('unicode.ToLower(unicode.ToUpper(r))','unicode.ToLower(r)'),('upper = upper ||','upper ='),('if !upper {','if s == "" { return "x" }; if !upper {'),('return strings.Map','if i>0 { return s }; return strings.Map')],
 'fee':[('if express && !(member && items >= 20)','if express'),('items >= 20','items > 20'),('items >= 20','items >= 19'),('member && items >= 20','items >= 20'),('items >= 10','items >= 9'),('if remote','if remote && !member'),('items == 0','items == 0 && !express')]}
def edit(s,p):
    a,b=p
    assert s.count(a)==1,a
    return s.replace(a,b)
def run(t,i):
    d=Path('work',i)
    d.mkdir(exist_ok=True,parents=True)
    p=Path('prompts',t)
    src=(p/'code.go').read_text()
    clean=src if t=='fold' else edit(src,('if express','if express && !(member && items >= 20)'))
    (d/'go.mod').write_text('module example.org/lab\n\ngo 1.27\n')
    (d/'starter_test.go').write_bytes((p/'starter_test.go').read_bytes())
    extra=Path('pack',i,'extra_test.go')
    add=extra.read_text() if extra.exists() else ''
    if add:(d/'extra_test.go').write_text(add)
    logs={}
    def test(name,code,cov=False):
        (d/'code.go').write_text(code)
        r=subprocess.run(['go','test','-v','-count=1','-timeout=8s']+(['-coverprofile=coverage'] if cov else []),cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=60)
        out=r.stdout.decode(errors='replace')
        logs[name]=out
        if r.returncode==0:return 0
        if '--- FAIL:' in out and 'panic:' not in out:return 1
        raise RuntimeError(out)
    if i.startswith('base'):
        assert test('starter',src,True)==0
        logs['profile']=(d/'coverage').read_text()
        assert '100.0% of statements' in logs['starter']
        for k,m in enumerate(gate[t]):assert test('gate'+str(k),edit(src,m))==1
        if t=='fold':assert test('equivalent',edit(src,('if !upper','if false && !upper')))==0
    assert test('clean',clean)==0
    call=edit(clean,('string {\n\tupper :=','string {\n println("CALLED")\n\tupper :=')) if t=='fold' else edit(clean,('int {','int {\n println("CALLED")'))
    assert test('count',call)==0
    calls=logs['count'].count('CALLED')-(3 if t=='fold' else 4)
    hits=''.join(str(test('defect'+str(k),edit(clean,m))) for k,m in enumerate(held[t]))
    Path('logs',i+'.json').write_text(json.dumps(logs,ensure_ascii=False,indent=2))
    print(i,t,calls,len(add.splitlines()),len(re.findall('^func Test',add,re.M)),hits,hits.count('1'),flush=True)
Path('logs').mkdir(exist_ok=True)
if sys.argv[1]=='base':
    for t in held:run(t,'base'+t)
else:
    for row in csv.DictReader(open('results/key.csv')):
        if row['h']=='1':
            assert Path('pack',row['id'],'answer.md').exists()
            run(row['task'],row['id'])
