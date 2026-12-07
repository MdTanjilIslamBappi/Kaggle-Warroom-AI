"""Print an .ipynb as plain text (markdown + code cells), no execution."""
import json, sys, glob
for p in sys.argv[1:]:
    for f in glob.glob(p + '/*.ipynb') if not p.endswith('.ipynb') else [p]:
        nb = json.load(open(f, encoding='utf-8'))
        print(f'##### {f}')
        for c in nb.get('cells', []):
            src = ''.join(c.get('source', ''))
            if c['cell_type'] == 'code':
                print('```py\n' + src + '\n```')
            else:
                print(src)
