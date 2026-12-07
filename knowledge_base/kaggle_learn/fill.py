"""Fill a Kaggle Learn exercise notebook with our answers: fill.py in.ipynb answers.json out.ipynb
answers.json = {"<cell index>": "<new source>"}; clears outputs."""
import json, sys
nb = json.load(open(sys.argv[1])); ans = json.load(open(sys.argv[2]))
for k, v in ans.items():
    c = nb['cells'][int(k)]; assert c['cell_type'] == 'code', k
    c['source'] = v
for c in nb['cells']:
    if c['cell_type'] == 'code':
        c['outputs'] = []; c['execution_count'] = None
json.dump(nb, open(sys.argv[3], 'w'), indent=1)
print('filled', len(ans), 'cells ->', sys.argv[3])
