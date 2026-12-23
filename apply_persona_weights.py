from pathlib import Path
import re
import pandas as pd

root = Path(r'C:/科研立项')
source = root/'216_Persona完整数据表.extracted.txt'
p = pd.read_csv(root/'Persona权重.csv', encoding='utf-8-sig')

text = source.read_text(encoding='utf-8')
weights = {}
pattern = re.compile(r'^\d+\s+(50岁及以上|30-49岁|18-29岁)\s+(男性|女性)\s+(城镇|农村)\s+(本科以下|本科及以上)\s+(<5万元/年|5-15万元/年|>15万元/年)\s+(风险厌恶型|风险中立型|风险偏好型)\s+\d+\s+(\d+(?:\.\d+)?)\s*$', re.M)
for m in pattern.finditer(text):
    age, sex, rural, edu, income, risk, pct = m.groups()
    weights[(age, sex, rural, edu, income, risk)] = float(pct) / 100

positive_weights = {key:value for key,value in weights.items() if value > 0}
parsed_positive = len(positive_weights)
if parsed_positive < 2:
    raise RuntimeError('可解析正权重过少，资料文本可能未完整提取')
weights = positive_weights
print(f'资料文本可解析正权重组合：{parsed_positive}；未解析正权重不补值')

income_template_map = {'低于5万':'<5万元/年','5-15万':'5-15万元/年','15万元以上':'>15万元/年'}
matched = 0
p['权重'] = p['权重'].astype(float)
for i, row in p.iterrows():
    key = (row['年龄'], row['性别'], row['城乡'], row['教育程度'], income_template_map[row['家庭收入']], '风险'+row['风险偏好'])
    value = weights.get(key, 0)
    p.at[i, '权重'] = value
    matched += bool(value)

# Use normalized proportions so the workbook can feed the weighted dispersion formula directly.
p['权重'] = p['权重'].astype(float) / p['权重'].sum()
p.to_csv(root/'Persona权重_真实.csv', index=False, encoding='utf-8-sig')
print('解析权重组合', len(weights))
print('匹配模板组合', matched)
print('归一化权重和', p['权重'].sum())
