import akshare as ak
import pandas as pd
from pathlib import Path

root = Path(r'c:/科研立项')
print('AKShare version check OK:', getattr(ak, '__version__', 'unknown'))
try:
    df = ak.index_stock_cons(symbol='000688')
    print('科创50成分股接口:', df.shape)
    print(df.head().to_string(index=False))
    df.to_csv(root/'科创50成分股真实数据.csv', index=False, encoding='utf-8-sig')
except Exception as e:
    print('科创50成分股接口失败:', repr(e))

try:
    df = ak.stock_zh_a_hist(symbol='688981', period='daily', start_date='20200101', end_date='20261104', adjust='qfq')
    print('科创板行情接口:', df.shape)
    print(df.head().to_string(index=False))
except Exception as e:
    print('科创板行情接口失败:', repr(e))
