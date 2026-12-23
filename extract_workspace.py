from docx import Document
from pathlib import Path
import os

root = Path(r'c:/科研立项')
out = root / 'extracted_text.txt'
with out.open('w', encoding='utf-8') as f:
    for p in sorted(root.glob('*.docx')):
        f.write(f'\n=== {p.name} ===\n')
        d = Document(p)
        for x in d.paragraphs:
            if x.text.strip():
                f.write(x.text + '\n')
        for ti, t in enumerate(d.tables):
            f.write(f'[TABLE {ti}]\n')
            for row in t.rows:
                f.write(' | '.join(c.text.replace('\n', ' ') for c in row.cells) + '\n')
print('done', out)
