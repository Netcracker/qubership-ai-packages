from pathlib import Path
import json,csv
p=Path('/home/t3/research/2026-12-28-test-authoring-rewrite')
for slot,model in [('M11','opus'),('M12','opus'),('M19','neon'),('M25','neon'),('M35','opus')]:
    key=slot+'_'+model
    d=json.loads((p/'comparison/main_defects'/(key+'_eval.json')).read_text())
    hm=json.loads((p/'arm_r/outputs'/key/'harvest_meta.json').read_text())
    flaky=set()
    for arm in ['original','rewrite']:
        for run in hm[arm+'_runs_3x']:flaky.update(run['failed_names'])
    for item in d['defects']:
        if not (item['orig_caught'] and not item['rw_caught'] or slot in ['M19','M35']):continue
        print(slot,item['defect_id'],end=' ')
        for arm in ['orig','rw']:
            names=item[arm+'_failed_names']
            print(arm,'errors',sum(n.startswith(('FILE_ERROR:','NO_JSON')) for n in names),'flaky',sum(n in flaky for n in names),'failed',len(names),end=' ')
        print()
