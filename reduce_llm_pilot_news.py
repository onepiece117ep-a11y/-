from pathlib import Path
import pandas as pd
root=Path(r'C:/科研立项')
p=root/'科创50正式新闻样本.csv'
d=pd.read_csv(p,encoding='utf-8-sig')
d=d.iloc[:50].copy()
d.to_csv(root/'科创50正式新闻LLM试推理50条.csv',index=False,encoding='utf-8-sig')
print(len(d),d.iloc[:,0].head().tolist())
