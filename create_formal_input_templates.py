from pathlib import Path
import pandas as pd

root=Path(r'C:/科研立项')
news=pd.DataFrame(columns=['新闻ID','股票代码','新闻标题','新闻摘要','发布时间','来源','来源链接','新闻类型'])
news.to_csv(root/'科创50正式新闻样本.csv',index=False,encoding='utf-8-sig')

personas=[]
for i in range(216):
    personas.append({
        'PersonaID':i+1,
        '年龄': ['18-29岁','30-49岁','50岁及以上'][i%3],
        '性别': ['男性','女性'][(i//3)%2],
        '城乡':['城镇','农村'][(i//6)%2],
        '家庭收入':['低于5万','5-15万','15万元以上'][(i//12)%3],
        '教育程度':['本科以下','本科及以上'][(i//36)%2],
        '风险偏好':['偏好型','中立型','厌恶型'][(i//72)%3],
        '权重':0
    })
pd.DataFrame(personas).to_csv(root/'Persona权重.csv',index=False,encoding='utf-8-sig')
print('已生成正式输入模板：科创50正式新闻样本.csv、Persona权重.csv')
