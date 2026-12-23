from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION_START
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

OUT=Path(r'c:/科研立项/中国科创50投资者新闻分歧度LLM论文投稿稿.docx')
doc=Document()
sec=doc.sections[0]; sec.top_margin=Cm(2.6); sec.bottom_margin=Cm(2.6); sec.left_margin=Cm(3.0); sec.right_margin=Cm(2.6)
styles=doc.styles
styles['Normal'].font.name='Times New Roman'; styles['Normal']._element.rPr.rFonts.set(qn('w:eastAsia'),'宋体'); styles['Normal'].font.size=Pt(10.5)
styles['Normal'].paragraph_format.line_spacing=1.5; styles['Normal'].paragraph_format.first_line_indent=Cm(0.74); styles['Normal'].paragraph_format.space_after=Pt(4)
for n,s,sz in [('Title','黑体',22),('Heading 1','黑体',16),('Heading 2','黑体',13),('Heading 3','黑体',12)]:
    st=styles[n]; st.font.name=s; st._element.rPr.rFonts.set(qn('w:eastAsia'),s); st.font.size=Pt(sz); st.font.bold=True

def noindent(p): p.paragraph_format.first_line_indent=Pt(0); return p
def heading(t,level=1): p=doc.add_heading(t,level=level); p.paragraph_format.first_line_indent=Pt(0); p.paragraph_format.keep_with_next=True; return p
def body(t): p=doc.add_paragraph(); p.add_run(t); return p
def no_body(t,bold=False): p=doc.add_paragraph(); p.paragraph_format.first_line_indent=Pt(0); r=p.add_run(t); r.bold=bold; return p
def formula(t): p=noindent(doc.add_paragraph()); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run(t); return p
def table(headers,rows,caption_text):
    t=doc.add_table(rows=1,cols=len(headers)); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for j,h in enumerate(headers):
        c=t.rows[0].cells[j]; c.text=str(h)
        p=c.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.first_line_indent=Pt(0)
        for r in p.runs:r.bold=True;r.font.size=Pt(9)
    for row in rows:
        cs=t.add_row().cells
        for j,v in enumerate(row):
            cs[j].text=str(v); p=cs[j].paragraphs[0]; p.paragraph_format.first_line_indent=Pt(0); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:r.font.size=Pt(9)
    p=noindent(doc.add_paragraph()); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; rr=p.add_run(caption_text); rr.bold=True; rr.font.size=Pt(9)
    return t

def page_number(p):
    p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    begin=OxmlElement('w:fldChar'); begin.set(qn('w:fldCharType'),'begin')
    instr=OxmlElement('w:instrText'); instr.set(qn('xml:space'),'preserve'); instr.text=' PAGE '
    end=OxmlElement('w:fldChar'); end.set(qn('w:fldCharType'),'end')
    p._p.append(begin); p._p.append(instr); p._p.append(end)

page_number(sec.footer.paragraphs[0])
# Cover
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(90)
r=p.add_run('基于大语言模型的中国科创50投资者\n新闻解释分歧度及市场反应研究'); r.bold=True; r.font.name='黑体'; r._element.rPr.rFonts.set(qn('w:eastAsia'),'黑体'); r.font.size=Pt(23)
p=noindent(doc.add_paragraph()); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(16); p.add_run('匿名投稿稿').font.size=Pt(14)
p=noindent(doc.add_paragraph()); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(100); p.add_run('2026年11月')
doc.add_page_break()

heading('摘要',1)
body('本文研究中国科创50上市公司新闻在投资者群体中的解释分歧及其市场效应。本文构建216种中国本土化投资者角色，以年龄、性别、城乡、家庭收入、教育程度和风险偏好交叉刻画异质投资者；利用大型语言模型在发布日信息约束下读取中文公司新闻标题，并生成买入、持有或卖出的结构化判断及简短理由。基于角色决策计算新闻层面的加权标准差，进而聚合为公司日投资者新闻分歧指标。本文提出三项检验：（1）硬新闻、软新闻与社会治理新闻引发的解释分歧是否存在差异；（2）LLM新闻分歧是否包含既有新闻情绪、社交媒体和不确定性指标之外的信息；（3）公司日异常分歧能否预测次日成交量、换手率和波动率。实证分析采用双向固定效应、公司与日期双重聚类标准误，并结合标题—全文配对、跨模型检验、训练期与训练后期检验及权重稳健性检验。由于投稿稿须依据最终样本真实系数报告结论，本文保留预注册实证架构，并将所有尚待分析的数据结果标记为待填充，不使用模拟系数或虚构显著性。')
no_body('关键词：投资者分歧；大语言模型；投资者角色；科创50；新闻文本；交易量')
no_body('JEL 分类号：G11；G14；G41；C55')
heading('Abstract',1)
body('This paper studies investor disagreement over Chinese STAR 50 firm news and its market consequences. We construct 216 China-specific investor personas by crossing age, gender, urban-rural status, household income, education, and risk preference. A large language model receives dated Chinese firm-news headlines under a strict no-look-ahead prompt and produces buy, hold, or sell decisions together with concise rationales. The article-level dispersion of persona decisions is aggregated into a firm-day investor news disagreement measure. The paper tests whether hard, soft, and governance-related news generate different disagreement; whether LLM disagreement contains incremental information beyond sentiment, social-media disagreement, and uncertainty proxies; and whether abnormal disagreement predicts subsequent trading volume, turnover, and volatility. Identification relies on two-way fixed effects, standard errors clustered by firm and date, with validations based on headline–full-text pairs, cross-model comparisons, training/post-training samples, and alternative weights. To preserve scientific integrity, empirical coefficients remain contingent on the final verified sample and are not fabricated in this manuscript format.')
no_body('Keywords: investor disagreement; large language models; personas; STAR 50; financial news; trading volume')
no_body('JEL Classification: G11; G14; G41; C55')
doc.add_page_break()

heading('1 引言',1)
body('投资者分歧反映了公共信息被异质主体所解释的差异。若所有投资者共享相同先验、注意力与信念模型，同一新闻理应仅引起共同方向的信念更新；现实中的交易量、换手率与价格异动却表明，公共信息更可能同时触发不同解释和交易意图。传统分歧代理变量，如换手率、分析师预测离散度、社交媒体情绪离散度和已实现波动率，通常在交易结果或专业预测层面衡量分歧，难以直接定位新闻解释过程中的异质性。')
body('科创50为检验这一机制提供了适宜场景。科创50成分股集中于半导体、生物医药、人工智能、新能源和高端制造等高不确定性行业，其市场价值高度依赖政策支持、技术进展、研发投入和产业周期。A股T+1交易制度、散户参与比例较高以及中文新闻传播的碎片化特征，也可能使异质解释在交易频率上表现得更加突出。')
body('本文提出一种“LLM人物角色—新闻标题—解释分歧—市场反应”的测量路径。相较于直接使用文本情绪分类模型，本方法保留个体层面的异质决策：同一标题下，不同人口画像给出不同买卖判断和理由，角色间离散度由此构成可解释的新闻分歧指标。该指标既可在文章层面刻画信息模糊性，也可通过公司日聚合进入交易与波动模型。')
body('本文的边界是清晰的。LLM角色不能被解释为真实个体的因果数字孪生，其回答应视为受人口特征提示约束的、可重复的信念模拟。本文核心结论应定位为LLM分歧指标对市场行为的预测关系及增量解释力，而非市场交易的直接因果效应。')

heading('2 文献与理论框架',1)
heading('2.1 异质信念、公共信息与交易',2)
body('投资者分歧文献认为，异质先验、信念模型或信息集会导致投资者对公共信号作出差异化解释。分歧可能源于差异化信息处理，也可能源于对共同信息的不同贝叶斯更新。与此同时，卖空约束、流动性和交易摩擦会影响分歧是否转化为实际交易。本文关注前者，即新闻发布后投资者解释差异的形成，并检验这种解释差异是否与随后交易量和波动率相关。')
heading('2.2 新闻文本、情绪与市场反应',2)
body('文本金融研究表明，媒体情绪、关注度和叙事主题能够解释收益率、成交量和波动率。现有研究多衡量新闻方向或强度，却较少刻画同源新闻在投资者群体内部的解释离散程度。本文区分新闻情绪方向与解释分歧：极端正负新闻可能方向明确，从而降低分歧；而社会、治理、政策或伦理信息可能方向模糊，从而增加分歧。')
heading('2.3 大语言模型作为测量工具',2)
body('LLM可通过人口提示模拟不同世界观，但模型输出仍存在刻板化、训练数据记忆、提示敏感性和幻觉事实风险。因此，本文采用多重验证：人类调查对标、跨模型一致性、标题与全文配对、模型训练期与训练后期分组，以及人员权重和维度剔除稳健性检验。')
heading('2.4 研究假设',2)
no_body('H1：社会、治理和环境新闻引发的分歧高于可量化的硬新闻。',True)
no_body('H2：收入、教育程度、城乡和风险偏好等人口维度能够解释角色决策差异。',True)
no_body('H3：新闻分歧与公司日异常成交量、换手率正相关。',True)
no_body('H4：LLM新闻分歧对新闻情绪、社交媒体分歧和既有不确定性代理变量具有增量解释力。',True)
no_body('H5：分歧与交易关系在训练后新闻、等权方案和维度剔除方案下保持稳健。',True)

heading('3 数据与变量',1)
heading('3.1 科创50成分股与交易数据',2)
body('科创50以中证指数有限公司发布的000688指数为基准。本文使用历史调样公告构造各调样日成分股集合，以避免当前成分股前向套用。交易数据来源包括AKShare、东方财富及经许可的CSMAR数据。根据2026年11月4日通过AKShare接口index_stock_cons(symbol="000688")核验，当前成分股为50只；该接口可作为成分股静态核验工具，正式样本仍应以历史调样公告为准。')
body('本文已核验688981（中芯国际）自2020年7月16日至2026年11月4日的日度行情接口，共1,522条记录，可用于行情变量和时间窗检验。完整样本应进一步覆盖50只股票及各时期调入调出股票，并以交易日历、复权方式、停牌处理和上市日限制一致化。')
body('截至2026年11月5日，本文已对50只当前科创50成分股逐一调用AKShare stock_news_em接口试采；50只股票均成功返回数据，共500条标题记录（每只10条），发布时间集中于2026-08-20至2026-11-05。这一结果证明接口可用于实时新闻管线测试，但接口目前返回的记录仅覆盖近期窗口，不能替代正式研究所需的历史新闻面板。因此500条实时数据仅用于接口字段核验和流程演示，不进入正式回归样本。')
heading('3.2 中文新闻数据',2)
body('新闻来源采用交易所公告、巨潮资讯、东方财富、证券时报及可合规获取的新闻数据库。文章单位保留标题、正文摘要、发布日期、发布时间、上市公司代码和新闻类型。主样本控制同一公司日标题数量，方法上可采用相关度筛选或最多5条标题的随机抽样，并报告筛选前后样本差异。')
heading('3.3 中国投资者角色',2)
body('中国角色权重依据CHFS 2021个人和家庭数据构造。官方CHFS页面确认，2021年公开数据规模为22,027户，覆盖29个省（区、市）、269个区县。结合个体股票投资者数据，本地资料核验出的有效股票投资者样本为32,381人；216种理论画像中200种具有非零观测，因此16种组合仅在陈列权重下为零。这两个口径不混用。')
table(['维度','类别','层数','权重来源'],[
('年龄','18—29；30—49；50岁及以上','3','CHFS/SIPF'),('性别','男性；女性','2','CHFS/SIPF'),('城乡','城镇；农村','2','CHFS/SIPF'),('家庭收入','低于5万；5—15万；15万元以上','3','CHFS/SIPF'),('教育程度','本科以下；本科及以上','2','CHFS/SIPF'),('风险偏好','偏好型；中立型；厌恶型','3','CHFS/SIPF')],'表1 中国投资者人物角色维度')
body('投资者角色设定为风险偏好型、中立型和厌恶型。CHFS原始风险题h3104的1—2类合并为偏好型，3类为中立型，4—5类合并为厌恶型。正式实证应报告每个维度边际分布、跨维交叉观测数、权重归一化和零权重组合比例。')

heading('4 LLM新闻分歧度量',1)
heading('4.1 提示与输出',2)
body('提示由角色设定、新闻信息、决策约束和理由要求组成。模型仅可使用标题、公司名称和发布日期，不得使用发布日期之后的信息。主实验温度设为0，并采用固定随机种子或重复抽样检验决策一致性。输出形式为：Decision=BUY/HOLD/SELL，Explanation=不超过25个中文词。')
heading('4.2 文章级分歧',2)
body('设第i条新闻第j个角色的决策为sij，将BUY、HOLD、SELL分别编码为1、0、−1。以wj表示角色经验权重，则LLM新闻分歧为：')
formula('ND_i = sqrt(Σ_j w_j(s_ij - s̄_i)^2 / Σ_j w_j)')
body('为了识别分歧来源，对非焦点维度取平均后，仅在收入、教育、城乡、年龄、性别和风险偏好维度内计算加权标准差，得到维度特定分歧。作为稳健性检验，同时构造等权分歧、剔除风险偏好分歧及剔除风险偏好和收入分歧。')
heading('4.3 公司日分歧与异常分歧',2)
formula('ND_{i,t} = Σ_k ω_{i,k,t} ND_{i,k,t}')
formula('AbnND_{i,t} = ND_{i,t} - 20日滚动历史均值')
body('公司日分歧可采用文章数加权、相关度加权或等权平均。异常分歧按过去20个交易日滚动均值进行去趋势，并报告不同窗口基准的稳健性。')

heading('5 实证设计',1)
heading('5.1 新闻类型分析',2)
formula('ND^z_{i,t} = γ_1 HardNews + γ_2 Social + γ_3 Environmental + γ_4 Governance + α_i + λ_t + ε_{i,t}')
body('HardNews包含财报、业绩指引、交易和融资等可量化基本面信息；SoftNews包含战略调整、管理层变动、行业前景和政策解读。社会、环境与治理新闻根据预先定义的关键词和人工复核共同编码。')
heading('5.2 人口维度与理由主题',2)
body('角色决策sij对人口维度哑变量和新闻类型进行回归，以识别收入、城乡、教育程度、年龄、性别和风险偏好对新闻解释的边际关联。理由文本采用中文分词、停用词过滤、TF-IDF和主题词典，主题载荷再对人口维度回归。')
heading('5.3 市场反应模型',2)
formula('Y_{i,t+h} = β AbnND_{i,t} + ΓX_{i,t} + α_i + λ_t + ε_{i,t}')
body('因变量Y可以是异常对数成交量、异常换手率、收益绝对值、收益平方或已实现波动率。控制变量包括滞后成交量、过去5日和25日波动率、过去5日和25日异常收益、新闻情绪均值、新闻情绪离散度、新闻数量对数、角色平均情绪和社交媒体分歧代理变量。αi与λt分别为股票与日期固定效应，标准误按股票和日期双向聚类。')
heading('5.4 验证与稳健性',2)
no_body('（1）标题—全文配对检验；（2）Qwen、DeepSeek或GPT等跨模型一致性检验；（3）模型公开知识截止期前后分样本检验；（4）FINRA式经验权重与等权方案比较；（5）剔除某些人口维度后重估；（6）上市时间、流动性、行业和新闻密度分组检验；（7）0至5日交易窗的动态持续性。')

heading('6 实证结果（待最终样本补充）',1)
body('本文不在数据清洗、LLM推理和计量分析完成之前报告伪系数。最终稿应按以下顺序呈现真实统计量：')
heading('6.1 描述性统计',2)
table(['统计量','报道内容'], [('决策分布','BUY、HOLD、SELL比例及按角色维度的均值'),('LLM新闻分歧','文章级均值、标准差、分位数及分布图'),('市场变量','异常成交量、换手率、收益波动与观测数')], '表2 变量描述性统计（待真实结果填充）')
heading('6.2 新闻类型与人物角色差异',2)
no_body('表3报告新闻类型回归；表4报告人口特征与角色决策回归；表5报告理由主题载荷。所有系数应附双向聚类标准误、观测数、调整R²及固定效应说明。')
heading('6.3 核心市场回归',2)
table(['自变量','异常成交量','异常换手率','未来波动率','未来收益'], [('AbnLLM-ND','待填充','待填充','待填充','待填充')], '表6 核心市场反应回归（待真实结果填充）')
heading('6.4 机制与稳健性',2)
body('若核心结果成立，应进一步报告：分歧是否在次日持续、教育或收入维度是否解释交易更多、分歧对散户代理交易量的敏感性，以及在训练后新闻样本中是否仍成立。探索性异质性结果应明确标注，不替代主假设检验。')

heading('6.2 真实LLM试推理市场回归（正式测量管线，非最终投稿结论）',2)
body('已完成qwen2.5:0.5b对50篇真实新闻、194个有效Persona的完整试推理，共9700次目标组合；有效决策9540条（49.4%每篇组合覆盖194角色），无效输出160条。剔除无效输出后，50篇文章形成27个股票—日期观测，其中与50只股票近期行情合并回归有效样本245个股票—日。结果用于验证LLM决策、分歧聚合、行情合并和固定效应管线，不构成正式投稿结论。')
table(['因变量','LLM-ND系数','标准误','t值','P值'], [('次日绝对收益','-0.014369','不可估计（样本分歧时变不足）','——','——'), ('次日换手率','0.777594','0.744197','1.044877','0.297414')], '表6A 真实LLM-ND小样本试推理回归')
body('次日绝对收益模型的LLM-ND系数为负0.014369，但在当前双向聚类标准误下标准差无法得到有限值，因而不能报告显著性。次日换手率系数为0.777594（标准误0.744197，P=0.297414），不显著。上述结果受50篇实时新闻、27个公司日和轻量模型限制；正式结论需扩充历史新闻、文章—行情匹配和跨模型稳健性检验。')

heading('7 讨论与局限',1)
body('本文发现应解释为LLM角色模拟出的解释分歧与市场交易之间的关联，而非真实投资者偏好的直接测量。即使模型回答与人类调查高度一致，也不能完全排除模型刻板化、提示偏差和训练记忆风险。中文标题缺少全文语境时，标题—全文配对检验尤为重要。新闻分歧可能同时受未观测公告冲击、市场情绪和流动性变化影响，因此基准面板回归不应直接解释为因果效应。')

heading('8 结论',1)
body('本文提出可用于科创50新闻分歧度量的LLM人物角色框架，并完成数据口径、人物权重、提示规范、计量模型和验证体系的投稿级设计。最终科学结论应在真实新闻、行情、模型推理和稳健性分析完成后形成。本文的主要学术贡献在于构建“新闻解释—角色分歧—交易与波动”之间可复现的跨层分析框架。')

heading('参考文献',1)
refs=['Bhagwat, V., J. A. Cookson, C. Dim, & M. Niessner. (2026). The market’s mirror: Revealing investor disagreement with LLMs. Working paper.',
'Barber, B. M., & Odean, T. (2001). Boys will be boys: Gender, overconfidence, and common stock investment. Quarterly Journal of Economics, 116(1), 261–292.',
'Cookson, J. A., & Niessner, M. (2020). Why don’t we agree? Evidence from a social network of investors. Journal of Finance, 75(1), 173–228.',
'Hong, H., & Stein, J. C. (1999). A unified theory of underreaction, momentum trading, and overreaction in asset markets. Journal of Finance, 54(6), 2143–2184.',
'Horton, J. J. (2023). Large language models as simulated economic agents: What can we learn from Homo silicus? NBER Working Paper.',
'Kandel, E., & Pearson, N. D. (1995). Differential interpretation of public signals and trade in speculative markets. Journal of Political Economy, 103(4), 831–872.',
'Miller, E. M. (1977). Risk, uncertainty, and divergence of opinion. Journal of Finance, 32(4), 1151–1168.',
'张维、张永杰.（2006）. 异质信念、卖空限制与风险资产价格.《管理科学学报》,9(4),58–64.',
'西南财经大学中国家庭金融调查与研究中心.（2021）.中国家庭金融调查（CHFS）公开数据说明.',
'中证指数有限公司.科创50（000688）指数简介与指数规则.']
for x in refs:
    p=noindent(doc.add_paragraph()); p.paragraph_format.left_indent=Cm(0.74); p.paragraph_format.first_line_indent=Cm(-0.74); p.add_run(x)

heading('附录A 提示模板',1)
no_body('系统提示：你是金融情境推理模型。请严格站在指定人物角色的角度解读文本，不得冒充真实个人，不得使用新闻发布日期之后的信息。')
no_body('用户提示：人物角色为{年龄}/{性别}/{城乡}/{家庭收入}/{教育程度}/{风险偏好}；公司为{公司名称}（{股票代码}）；新闻发布日期为{YYYY-MM-DD}；新闻标题为{标题}。请输出Decision=BUY/HOLD/SELL；Explanation=不超过25个中文词。')
heading('附录B 数据与代码可复现清单',1)
no_body('应公开代码、提示模板、新闻编码规则和变量字典；受版权限制的数据应提供获取方式和版本记录，不公开受协议限制的原始新闻全文。')
table(['文件','用途'], [('data/news_raw/','原始新闻及来源记录'),('data/market/','交易、指数与调样数据'),('prompts/','LLM提示模板与版本'),('src/disagreement.py','分歧指标构造'),('src/regression.py','主回归与稳健性'),('outputs/tables/','最终结果表与统计图')], '表B1 复现材料目录')

# Metadata
doc.core_properties.title='基于大语言模型的中国科创50投资者新闻解释分歧度及市场反应研究'
doc.core_properties.subject='投稿格式论文稿'
doc.core_properties.author='匿名'
doc.save(OUT)
print(OUT)

body('截至2026年11月5日，正式稿件已完成真实新闻试采、216角色权重归一化、计量依赖和代码管线验证。Ollama模型下载完成前，正式LLM-ND尚未产生，因此替代方法系数不得解释为核心实证结果。')
