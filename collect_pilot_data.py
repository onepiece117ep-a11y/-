import akshare as ak
import pandas as pd
from pathlib import Path
from datetime import datetime

root=Path(r'c:/科研立项')
cons=pd.read_csv(root/'科创50成分股真实数据.csv', encoding='utf-8-sig')
symbols=cons['品种代码'].astype(str).str.zfill(6).tolist()
frames=[]
errors=[]
for code in symbols:
    try:
        news=ak.stock_news_em(symbol=code)
        news['symbol']=code
        frames.append(news)
    except Exception as e:
        errors.append((code,type(e).__name__,str(e)))

if frames:
    all_news=pd.concat(frames,ignore_index=True)
    all_news.to_csv(root/'科创50实时新闻标题.csv',index=False,encoding='utf-8-sig')
    print('news rows',len(all_news),'stocks',all_news['symbol'].nunique())
print('news errors',len(errors),errors[:10])
