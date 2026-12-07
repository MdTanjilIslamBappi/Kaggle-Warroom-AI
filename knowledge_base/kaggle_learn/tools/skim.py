"""Skim a notebook: markdown cells truncated, code cells truncated. Read-only."""
import json, sys, glob
n = int(sys.argv[1]); 
for p in sys.argv[2:]:
    for f in glob.glob(p + '/*.ipynb'):
        nb = json.load(open(f, encoding='utf-8'))
        print('#####', f.split('/')[-1])
        for c in nb['cells']:
            s = ''.join(c['source']).strip()
            if not s or 'learntools' in s or 'This notebook is an exercise' in s or 'Have questions or comments' in s: continue
            t = 'M' if c['cell_type'] == 'markdown' else 'C'
            print(t + ':', s[:n].replace('\n', ' | '))
