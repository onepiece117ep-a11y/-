from pathlib import Path
import pandas as pd
import numpy as np
import akshare as ak
from linearmodels.panel import PanelOLS

ROOT=Path(r'C:/科研立项')
RAW=ROOT/'LLM_Persona推理结果.csv'
NEWS=ROOT/'科创50正式新闻样本.csv'

D=pd.read_csv(RAW,encoding='utf-8-sig')
D=D[D['decision'].isin(['BUY','HOLD','SELL'])].copy()
D['score']=D['decision'].map({'SELL':-1,'HOLD':0,'BUY':1})
D['weight']=pd.to_numeric(D['weight'],errors='coerce').fillna(0)

def ws(g):
    w=g['weight'].to_numpy(float); x=g['score'].to_numpy(float)
    if w.sum()==0: return np.nan
    m=np.average(x,weights=w)
    return float(np.sqrt(np.average((x-m)**2,weights=w)))

article=D.groupby(['news_id','stock_code','publish_time','title'],sort=False).apply(ws).rename('llm_nd').reset_index()
article.to_csv(ROOT/'科创50_LLM新闻分歧.csv',index=False,encoding='utf-8-sig')
article['date']=pd.to_datetime(article['publish_time'],errors='coerce').dt.normalize()
day=article.groupby(['stock_code','date'],as_index=False).agg(llm_nd=('llm_nd','mean'),news_count=('news_id','nunique'))
day.to_csv(ROOT/'科创50_LLM公司日分歧.csv',index=False,encoding='utf-8-sig')

codes=day['stock_code'].astype(str).unique().tolist()
frames=[]
for code in codes:
    x=ak.stock_zh_a_hist(symbol=code,period='daily',start_date='20260820',end_date='20261106',adjust='qfq')
    if x is None or len(x)==0: continue
    frames.append(pd.DataFrame({'stock_code':code,'date':pd.to_datetime(x.iloc[:,0]),
                                'close':pd.to_numeric(x.iloc[:,3],errors='coerce'),
                                'volume':pd.to_numeric(x.iloc[:,6],errors='coerce'),
                                'turnover':pd.to_numeric(x.iloc[:,11],errors='coerce')}))
market=pd.concat(frames,ignore_index=True).sort_values(['stock_code','date'])
market['stock_code']=market['stock_code'].astype(str).str.strip()
day['stock_code']=day['stock_code'].astype(str).str.strip()
market['date']=pd.to_datetime(market['date']).dt.normalize()
day['date']=pd.to_datetime(day['date']).dt.normalize()
market['ret']=market.groupby('stock_code')['close'].transform(lambda s:s.pct_change())
market['next_abs_ret']=market.groupby('stock_code')['ret'].shift(-1).abs()
market['next_turnover']=market.groupby('stock_code')['turnover'].shift(-1)
market['log_volume']=np.log1p(market['volume'])
df=market.merge(day,on=['stock_code','date'],how='left')
df[['llm_nd','news_count']]=df[['llm_nd','news_count']].fillna(0)
df=df.dropna(subset=['next_abs_ret','next_turnover']).copy()
df['date_id']=df['date'].map({d:i for i,d in enumerate(sorted(df['date'].unique()))})
df=df.set_index(['stock_code','date_id'])

results=[]
for outcome in ['next_abs_ret','next_turnover']:
    fit=PanelOLS(df[outcome],df[['llm_nd','ret','log_volume']],entity_effects=True,time_effects=True).fit(cov_type='clustered',cluster_entity=True,cluster_time=True)
    for v in fit.params.index:
        results.append({'outcome':outcome,'variable':v,'coefficient':float(fit.params[v]),'std_error':float(fit.std_errors[v]),'t_stat':float(fit.tstats[v]),'p_value':float(fit.pvalues[v]),'nobs':int(fit.nobs),'rsquared':float(fit.rsquared)})
pd.DataFrame(results).to_csv(ROOT/'科创50_LLM真实回归结果.csv',index=False,encoding='utf-8-sig')
print('articles',len(article),'company_days',len(day),'market_rows',len(df),'results_rows',len(results))
print(pd.DataFrame(results).to_string(index=False))
