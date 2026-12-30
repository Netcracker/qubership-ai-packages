"""peek.py NAME: counts and distinct reasons in one classifier output."""
import sys,json,collections
d=json.load(open(f'/home/t3/tmp/test-survival/judge/{sys.argv[1]}.json')); print(len(d),collections.Counter((v['cause'],v['confidence']) for v in d)); s=collections.OrderedDict()
for v in d: s.setdefault((v['cause'],v['commit'],v['why'][:50]),[]).append(v)
for k,l in s.items(): print(len(l),l[0]['case'],l[0]['test'],k[0],k[1],l[0]['why'][:380])
