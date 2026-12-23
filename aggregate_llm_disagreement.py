from pathlib import Path
import pandas as pd
import numpy as np

ROOT=Path(r'C:/科研立项')
src=ROOT/'LLM_Persona推理结果.csv'
out=ROOT/'科创50_LLM新闻分歧.csv'
valid=ROOT/'科创50_LLM公司日分歧.csv'

d=pd.read_csv(src,encoding='utf-8-sig')
d=d[d['decision'].isin(['BUY','HOLD','SELL'])].copy()
d['score']=d['decision'].map({'SELL':-1,'HOLD':0,'BUY':1})
d['weight']=pd.to_numeric(d['weight'],errors='coerce')

def weighted_std(g):
    w=g['weight'].fillna(0).to_numpy(float)
    x=g['score'].to_numpy(float)
    if w.sum()==0:return np.nan
    mean=np.average(x,weights=w)
    return float(np.sqrt(np.average((x-mean)**2,weights=w)))

article=d.groupby(['news_id','stock_code','publish_time','title'],sort=False).apply(weighted_std,include_groups=False).rename('llm_nd').reset_index()
article.to_csv(out,index=False,encoding='utf-8-sig')
daily=d.merge(article[['news_id','llm_nd']],on='news_id',how='left')
daily['date']=pd.to_datetime(daily['publish_time'],errors='coerce').dt.normalize()
daily=daily.drop_duplicates('news_id')
day=daily.groupby(['stock_code','date'],as_index=False).agg(llm_nd=('llm_nd','mean'),news_count=('news_id','nunique'))
day.to_csv(valid,index=False,encoding='utf-8-sig')
print('valid records',len(d),'articles',len(article),'company-days',len(day),'invalid',len(pd.read_csv(src,encoding='utf-8-sig'))-len(d))
