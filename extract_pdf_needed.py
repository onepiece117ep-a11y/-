from pypdf import PdfReader
from pathlib import Path
root=Path(r'c:/科研立项')
for p in root.glob('*.pdf'):
    r=PdfReader(p)
    print('\n===',p.name,'pages',len(r.pages),'===')
    text=[]
    for i,page in enumerate(r.pages):
        t=page.extract_text() or ''
        text.append(f'\n[P{i+1}]\n{t}')
    out=root/(p.stem+'.extracted.txt')
    out.write_text(''.join(text),encoding='utf-8')
    print('saved',out.name)
