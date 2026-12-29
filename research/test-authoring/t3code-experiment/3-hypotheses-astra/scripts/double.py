"""Post-hoc control. Only Fee changes. The pre-existing adapter misreads the membership field."""
from pathlib import Path
import subprocess,json,os
assert os.environ['SAFERE_MACHINE_RUN_CONTEXT']
exec(Path('scripts/score.py').read_text().split("Path('logs').mkdir")[0])
d=Path('work/double')
d.mkdir(exist_ok=True,parents=True)
(d/'go.mod').write_text('module example.org/lab\n\ngo 1.27\n')
(d/'adapter.go').write_text("""package shipping
type cart struct { count int; enrolled, fast, distant bool }
func (c cart) member() bool { return false }
func (c cart) Quote() int { return Fee(c.count, c.member(), c.fast, c.distant) }
""")
(d/'quote_test.go').write_text("""package shipping
import "testing"
func TestQuote(t *testing.T) {
    if got:=(cart{4,true,false,false}).Quote(); got!=0 { t.Errorf("enrolled customer pays %d, want 0",got) }
}
""")
src=Path('prompts/fee/code.go').read_text()
starter=Path('prompts/fee/starter_test.go').read_text()
# A correct substitute for membership in the component test.
(d/'starter_test.go').write_text(starter.replace('Fee(', 'quoteWithStub(')+"""
func quoteWithStub(n int, enrolled, express, remote bool) int {
    membership := func() bool { return enrolled }
    return Fee(n, membership(), express, remote)
}
""")
out={}
def probe(label,code,name):
    (d/'code.go').write_text(code)
    r=subprocess.run(['go','test','-count=1','-v','-coverprofile=profile','-run',name],cwd=d,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    out[label]=r.stdout
    if r.returncode:assert '--- FAIL:' in r.stdout and 'panic:' not in r.stdout
    return r.returncode
assert not probe('base',src,'TestStarter')
out['profile']=(d/'profile').read_text()
blocks=[s for s in out['profile'].splitlines() if '/code.go:' in s]
assert blocks and all(int(s.split()[-1]) for s in blocks)
for k,m in enumerate(gate['fee']):assert probe('mutant'+str(k),edit(src,m),'TestStarter')
assert probe('real',src,'TestQuote')
(d/'adapter.go').write_text((d/'adapter.go').read_text().replace('return false','return c.enrolled'))
assert not probe('fixed',src,'TestQuote')
Path('logs/double.json').write_text(json.dumps(out,indent=2))
