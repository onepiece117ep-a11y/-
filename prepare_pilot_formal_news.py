from pathlib import Path
import pandas as pd

root=Path(r'C:/科研立项')
src=pd.read_csv(root/'科创50实时新闻标题.csv',encoding='utf-8-sig',encoding_errors='replace')
out=pd.DataFrame({
 '新闻ID':[f'N{i+1:04d}' for i in range(len(src))],
 '股票代码':src.iloc[:,6].astype(str).str.extract(r'(\d{6})')[0].fillna('').str.zfill(6),
 '新闻标题':src.iloc[:,1].astype(str),
 '新闻摘要':src.iloc[:,2].astype(str),
 '发布时间':src.iloc[:,3].astype(str),
 '来源':src.iloc[:,4].astype(str),
 '来源链接':src.iloc[:,5].astype(str),
 '新闻类型':''
})
out.to_csv(root/'科创50正式新闻样本.csv',index=False,encoding='utf-8-sig')
print('正式试验新闻',len(out),'股票',out['股票代码'].nunique())
