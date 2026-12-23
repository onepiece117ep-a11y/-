from pathlib import Path
import csv
import json
import time
import requests
import pandas as pd
import os

ROOT = Path(r'C:/科研立项')
NEWS_FILE = ROOT/'科创50正式新闻LLM试推理50条.csv'
WEIGHT_FILE = ROOT/'Persona权重_真实.csv' if (ROOT/'Persona权重_真实.csv').exists() else ROOT/'Persona权重.csv'
OUT_RAW = ROOT/'LLM_Persona原始输出.jsonl'
OUT_CSV = ROOT/'LLM_Persona推理结果.csv'
OLLAMA_URL = 'http://127.0.0.1:11434/api/generate'
MODEL = 'qwen2.5:0.5b'

required_news = {'股票代码','新闻标题','发布时间'}

def load_inputs():
    if not NEWS_FILE.exists():
        raise FileNotFoundError(f'缺少正式新闻输入：{NEWS_FILE}')
    if not WEIGHT_FILE.exists():
        raise FileNotFoundError(f'缺少Persona权重：{WEIGHT_FILE}')
    news = pd.read_csv(NEWS_FILE, encoding='utf-8-sig')
    news.columns = ['新闻ID','股票代码','新闻标题','新闻摘要','发布时间','来源','来源链接','新闻类型'][:len(news.columns)]
    weights = pd.read_csv(WEIGHT_FILE, encoding='utf-8-sig')
    weights.columns = ['PersonaID','年龄','性别','城乡','教育程度','家庭收入','风险偏好','权重'][:len(weights.columns)]
    missing = required_news - set(news.columns)
    if missing:
        raise ValueError(f'正式新闻缺少字段：{sorted(missing)}')
    return news, weights


def build_prompt(row, persona):
    return f'''你是金融新闻解释模型。请严格站在以下人物角色角度解读新闻，不得使用发布日期之后的信息，也不得编造事实。
人物角色：{json.dumps(persona, ensure_ascii=False)}
公司代码：{row['股票代码']}
发布日期：{row['发布时间']}
新闻标题：{row['新闻标题']}
请只输出一个JSON对象，格式为：{{"decision":"BUY|HOLD|SELL","explanation":"不超过25个中文词"}}
'''


def call_ollama(prompt, temperature=0):
    payload = {'model': MODEL, 'prompt': prompt, 'stream': False,
               'options': {'temperature': temperature, 'seed': 0, 'num_predict': 80}}
    response = requests.post(OLLAMA_URL, json=payload, timeout=180)
    response.raise_for_status()
    return response.json()['response']


def parse_json(text):
    text = text.strip()
    start = text.find('{')
    end = text.rfind('}')
    if start >= 0 and end >= start:
        text = text[start:end+1]
    obj = json.loads(text)
    decision = obj['decision'].strip().upper()
    if decision not in {'BUY','HOLD','SELL'}:
        raise ValueError('decision必须为BUY、HOLD或SELL')
    return decision, str(obj.get('explanation','')).strip()


def main():
    news, weights = load_inputs()
    weights = weights[pd.to_numeric(weights['权重'], errors='coerce').fillna(0) > 0].copy()
    weights['权重'] = weights['权重'].astype(float)
    if abs(weights['权重'].sum() - 1) > 1e-6:
        weights['权重'] = weights['权重'] / weights['权重'].sum()
    models = requests.get('http://127.0.0.1:11434/api/tags', timeout=30).json().get('models', [])
    names = [m.get('name', '') for m in models]
    if MODEL not in names and MODEL + ':latest' not in names:
        raise RuntimeError(f'模型未就绪：{MODEL}；可用模型：{names}')
    # Resume completed news-persona pairs from a local CSV if it exists.
    start_rows = []
    if OUT_CSV.exists():
        prior = pd.read_csv(OUT_CSV, encoding='utf-8-sig')
        start_rows = prior.to_dict('records')
        print(f'断点续跑：已恢复{len(start_rows)}条记录')
    rows_out = start_rows
    completed = {(str(r.get('news_id')), str(r.get('persona_id'))) for r in start_rows}
    raw_mode = 'a' if OUT_RAW.exists() else 'w'
    with OUT_RAW.open(raw_mode, encoding='utf-8') as raw:
        for _, news_row in news.iterrows():
            for _, persona_row in weights.iterrows():
                key = (str(news_row.get('新闻ID', '')), str(persona_row.get('PersonaID', '')))
                if key in completed:
                    continue
                persona = persona_row.dropna().to_dict()
                prompt = build_prompt(news_row.to_dict(), persona)
                response_text = call_ollama(prompt)
                try:
                    decision, explanation = parse_json(response_text)
                except Exception as exc:
                    decision, explanation = 'INVALID', f'解析失败：{exc}'
                record = {
                    'news_id': news_row.get('新闻ID', ''),
                    'stock_code': str(news_row['股票代码']).zfill(6),
                    'publish_time': str(news_row['发布时间']),
                    'title': str(news_row['新闻标题']),
                    'persona_id': persona_row.get('PersonaID', ''),
                    'weight': persona_row.get('权重', 1.0),
                    'decision': decision,
                    'explanation': explanation,
                    'model': MODEL,
                    'temperature': 0,
                    'raw_response': response_text,
                }
                raw.write(json.dumps(record, ensure_ascii=False) + '\n')
                rows_out.append(record)
                time.sleep(0.01)
                if len(rows_out) % 50 == 0:
                    pd.DataFrame(rows_out).to_csv(OUT_CSV, index=False, encoding='utf-8-sig')
    pd.DataFrame(rows_out).to_csv(OUT_CSV, index=False, encoding='utf-8-sig')
    print(f'新闻数：{len(news)}；Persona数：{len(weights)}；推理记录：{len(rows_out)}')
    print(OUT_CSV)

if __name__ == '__main__':
    main()
