from pathlib import Path
import itertools
import pandas as pd
import numpy as np
import akshare as ak
from linearmodels.panel import PanelOLS

ROOT = Path(r'C:/科研立项')
OUT = ROOT / '科创50替代方法真实实证结果.csv'
audit = ROOT / '替代方法实证运行审计.txt'
cons = pd.read_csv(ROOT/'科创50成分股真实数据.csv', encoding='utf-8-sig')
code_col = next((c for c in cons.columns if '代码' in c), cons.columns[0])
codes = cons[code_col].astype(str).str.extract(r'(\d{6})')[0].dropna().unique().tolist()

news = pd.read_csv(ROOT/'科创50实时新闻标题.csv', encoding='utf-8-sig')
title_col = news.columns[1]
time_col = next((c for c in news.columns if '时间' in c), news.columns[3])
news['date'] = pd.to_datetime(news[time_col], errors='coerce').dt.normalize()
news['code'] = news['symbol'].astype(str).str.extract(r'(\d{6})')[0]

positive = ['增长', '上涨', '突破', '创新高', '盈利', '扭亏', '中标', '增长超预期', '批产', '获批', '合作', '订单', '回购', '增持']
negative = ['下降', '下跌', '亏损', '减持', '处罚', '违规', '退市', '风险', '诉讼', '调查', '降级', '巨亏', '缩水', '下调']

def sentiment(text):
    s = str(text).replace('\ufffd', '')
    p = sum(2 if w in s else 0 for w in positive)
    n = sum(2 if w in s else 0 for w in negative)
    if '研究' in s or '前瞻' in s: p += 1
    return float(p - n)

# Deterministic fallback personas, used only when LLM is unavailable.
personas = []
for age, sex, rural, income, education, risk in itertools.product(range(3), range(2), range(2), range(3), range(2), range(3)):
    personas.append(dict(age=age, sex=sex, rural=rural, income=income, education=education, risk=risk))

rows = []
for _, r in news.dropna(subset=['date']).iterrows():
    base = sentiment(r[title_col])
    title = str(r[title_col])
    ambiguous = any(w in title for w in ['计划', '拟', '或', '可能', '关注', '监管', '调查'])
    decisions=[]
    for p in personas:
        score = base
        score += 0.35*p['risk'] if base >= 0 else -0.35*(2-p['risk'])
        score += 0.10*(p['income']-1)
        score += 0.08*(p['education']*2-1)
        if ambiguous:
            score -= 0.18*(p['risk']-1)
        decisions.append(float(np.clip(score, -3, 3)))
    mean = np.mean(decisions)
    disp = np.std(decisions)
    rows.append({'date':r['date'], 'code':r['code'], 'title_disagreement':disp,
                 'title_sentiment':mean, 'base_sentiment':base})
article = pd.DataFrame(rows)
daily_news = article.groupby(['code','date'], as_index=False).agg(
    nd=('title_disagreement','mean'), sentiment=('title_sentiment','mean'),
    base_sentiment=('base_sentiment','mean'), news_count=('title_disagreement','size'))

market_frames=[]
errors=[]
for code in codes:
    try:
        x=ak.stock_zh_a_hist(symbol=code,period='daily',start_date='20260820',end_date='20261105',adjust='qfq')
        if x is not None and len(x):
            y=pd.DataFrame({
                'date':pd.to_datetime(x.iloc[:,0]), 'code':code,
                'open':pd.to_numeric(x.iloc[:,2],errors='coerce'),
                'close':pd.to_numeric(x.iloc[:,3],errors='coerce'),
                'high':pd.to_numeric(x.iloc[:,4],errors='coerce'),
                'low':pd.to_numeric(x.iloc[:,5],errors='coerce'),
                'volume':pd.to_numeric(x.iloc[:,6],errors='coerce'),
                'amount':pd.to_numeric(x.iloc[:,7],errors='coerce'),
                'turnover':pd.to_numeric(x.iloc[:,11],errors='coerce')})
            market_frames.append(y)
    except Exception as e:
        errors.append((code,repr(e)))
market=pd.concat(market_frames,ignore_index=True)
market=market.sort_values(['code','date'])
market['ret']=market.groupby('code')['close'].transform(lambda s:s.pct_change())
market['next_ret']=market.groupby('code')['ret'].shift(-1)
market['next_abs_ret']=market.groupby('code')['ret'].shift(-1).abs()
market['log_volume']=np.log1p(market['volume'])
market['log_amount']=np.log1p(market['amount'])
market['next_turnover']=market.groupby('code')['turnover'].shift(-1)
market.to_csv(ROOT/'科创50试采行情.csv',index=False,encoding='utf-8-sig')

df=market.merge(daily_news,on=['code','date'],how='left')
df[['nd','sentiment','base_sentiment','news_count']]=df[['nd','sentiment','base_sentiment','news_count']].fillna(0)
df['company_day']=df['code'].astype(str)+'_'+df['date'].dt.strftime('%Y-%m-%d')
# remove missing outcomes and require variation
panel=df.dropna(subset=['next_abs_ret','log_volume','next_ret']).copy()
panel['date_id']=panel['date'].map({d:i for i,d in enumerate(sorted(panel['date'].unique()))})
panel=panel.set_index(['code','date_id'])
controls=['nd','sentiment','base_sentiment','news_count','ret','log_volume']

results=[]
for outcome in ['next_abs_ret','next_ret','next_turnover']:
    y=panel[outcome]
    available=[c for c in controls if c in panel.columns]
    X=panel[available]
    model=PanelOLS(y,X,entity_effects=True,time_effects=True)
    fit=model.fit(cov_type='clustered',cluster_entity=True,cluster_time=True)
    for var in available:
        results.append({'outcome':outcome,'variable':var,'coefficient':fit.params[var],
                        'std_error':fit.std_errors[var],'t_stat':fit.tstats[var],
                        'p_value':fit.pvalues[var],'nobs':int(fit.nobs),'rsquared':fit.rsquared})

pd.DataFrame(results).to_csv(OUT,index=False,encoding='utf-8-sig')
print('codes',len(codes),'market_rows',len(market),'news_rows',len(news),'panel_rows',len(panel),'errors',len(errors))
print(pd.read_csv(OUT,encoding='utf-8-sig').to_string(index=False))

audit.write_text(
    '替代方法实证运行审计\n'
    f'股票数: {len(codes)}\n'
    f'行情公司日观测数: {len(market)}\n'
    f'实时新闻数: {len(news)}\n'
    f'有效面板回归观测数: {len(panel)}\n'
    '方法说明: 确定性词典规则模拟人物角色；不属于正式LLM人物角色推理。\n'
    '标准误: 股票与日期双向聚类；模型包含股票和日期固定效应。\n', encoding='utf-8-sig')
