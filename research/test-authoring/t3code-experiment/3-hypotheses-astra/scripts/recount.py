import csv, collections, pathlib
root=pathlib.Path(__file__).resolve().parents[2]
def read(n,study='test-authoring-rewrite'):
    return list(csv.DictReader((root/f'2026-12-28-{study}/results/{n}.csv').open()))
for name in ['part1_deleted_tests_failures','part4_test_maintenance']:
    rows=read(name,'t3code-tests')
    counter=collections.Counter()
    for r in rows:counter[r['class']]+=int(r['num_failed_tests']) if 'num_failed_tests' in r else 1
    print(name,len(rows),counter)
R=read('arm_r_paired')
V=read('arm_v_verdicts')
print(collections.Counter((r['source_kind'],r['neon_action']) for r in V))
for a in ['orig','rw']:
    print(a,{k:sum(int(r[a+'_'+k]) for r in R) for k in ['tests','lines','own_mocks','caught_blind']})
    print(collections.Counter(r['surv_14d_'+a+'_cause'] for r in R if all(r['surv_14d_'+b+'_cause']!='harness_or_overlay_artifact' for b in ['orig','rw'])))
    print('avg PR',sum(int(r[a+'_caught_blind'])/int(r['defects_blind_inc']) for r in R)/len(R))
for x in ['defects_blind_inc','orig_caught_blind','rw_caught_blind','orig_own_mocks','rw_own_mocks']:
    print(x,sum(int(r[x]) for r in R if r['slot_id']!='M05'))
print('new',[(r['slot_id'],r['rw_own_layer_mock']) for r in R if r['orig_own_mocks']=='0' and r['rw_own_mocks']!='0'])
print('valid',sum(int(r['defects_blind_inc']) for r in R))
for extra in [0,6]:
    sub=[r for r in R if int(r['rw_tests'])>=max(2*int(r['orig_tests']),int(r['orig_tests'])+extra) and int(r['rw_caught_blind'])<=int(r['orig_caught_blind'])]
    print(extra,len(sub),[(r['slot_id'],r['orig_tests'],r['rw_tests'],r['rw_caught_blind'],r['orig_caught_blind']) for r in sub])
for model in ['opus','neon']:
    dual=read('dual_model_comparison')
    print(model,len(dual),[sum(int(r[model+'_'+k]) for r in dual) for k in ['lines','caught_blind']])
print('negative',[(r['slot_id'],r['defect_id']) for r in read('defects_eval') if r['orig_caught']=='True' and r['rw_caught']=='False' and r['valid']=='True' and any(t['slot_id']==r['slot_id'] and t['model']==r['model'] for t in R)])
for r in R:
    dd=[x for x in read('defects_eval') if x['slot_id']==r['slot_id'] and x['valid']=='True' and x['blind_include']=='True']
    for side in ['orig','rw']:
        total=sum(x[side+'_caught']=='True' for x in dd)
        if int(r[side+'_caught_blind'])!=total:print('raw vs clean',r['slot_id'],side,len(dd),total,r[side+'_caught_blind'])
