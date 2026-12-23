from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

OUT = Path(r'c:/科研立项/中国科创50投资者新闻分歧度LLM正式研究方案.docx')
doc = Document()
sec = doc.sections[0]
sec.top_margin = Cm(2.5); sec.bottom_margin = Cm(2.5)
sec.left_margin = Cm(3); sec.right_margin = Cm(2.5)
sec.header_distance = Cm(1.2); sec.footer_distance = Cm(1.2)

styles = doc.styles
styles['Normal'].font.name = 'Times New Roman'
styles['Normal'].font.size = Pt(10.5)
styles['Normal']._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
styles['Normal'].paragraph_format.line_spacing = 1.5
styles['Normal'].paragraph_format.first_line_indent = Cm(0.74)
styles['Normal'].paragraph_format.space_after = Pt(6)
for name, size in [('Title',22),('Subtitle',14),('Heading 1',16),('Heading 2',14),('Heading 3',12)]:
    st=styles[name]; st.font.name='黑体'; st._element.rPr.rFonts.set(qn('w:eastAsia'),'黑体'); st.font.size=Pt(size); st.font.color.rgb=RGBColor(32,32,32)

# Helpers
def set_cell_text(cell,text,bold=False,color=None):
    cell.text=''
    p=cell.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.first_line_indent=Pt(0)
    r=p.add_run(str(text)); r.bold=bold; r.font.name='宋体'; r._element.rPr.rFonts.set(qn('w:eastAsia'),'宋体'); r.font.size=Pt(9)
    if color: r.font.color.rgb=color

def shade(cell,fill='D9EAF7'):
    tcPr=cell._tc.get_or_add_tcPr(); shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),fill); tcPr.append(shd)

def add_table(headers, rows, widths=None):
    t=doc.add_table(rows=1, cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.style='Table Grid'
    for j,h in enumerate(headers): set_cell_text(t.rows[0].cells[j],h,True); shade(t.rows[0].cells[j])
    for row in rows:
        cells=t.add_row().cells
        for j,v in enumerate(row): set_cell_text(cells[j],v)
    if widths:
        for i,w in enumerate(widths):
            for cell in t.columns[i].cells: cell.width=Cm(w)
    doc.add_paragraph().paragraph_format.space_after=Pt(0)
    return t

def add_heading(text,level=1):
    p=doc.add_heading(text,level=level); p.paragraph_format.first_line_indent=Pt(0); p.paragraph_format.keep_with_next=True
    return p

def add_body(text,bold_prefix=None,indent=True):
    p=doc.add_paragraph()
    p.paragraph_format.first_line_indent=Cm(0.74) if indent else Pt(0)
    if bold_prefix and text.startswith(bold_prefix):
        p.add_run(bold_prefix).bold=True; p.add_run(text[len(bold_prefix):])
    else: p.add_run(text)
    return p

def add_noindent(text,bold=False):
    p=doc.add_paragraph(); p.paragraph_format.first_line_indent=Pt(0)
    r=p.add_run(text); r.bold=bold
    return p

def add_bullet(text,level=0):
    p=doc.add_paragraph(style='List Bullet' if level==0 else 'List Bullet 2'); p.paragraph_format.first_line_indent=Pt(0); p.add_run(text); return p

def add_formula(text):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.first_line_indent=Pt(0)
    r=p.add_run(text); r.font.name='Cambria Math'; r._element.rPr.rFonts.set(qn('w:eastAsia'),'Cambria Math'); r.font.size=Pt(11)
    return p

def caption(text):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.first_line_indent=Pt(0)
    r=p.add_run(text); r.bold=True; r.font.size=Pt(9)
    return p

# header/footer
header=sec.header.paragraphs[0]; header.text='基于大语言模型的中国科创50投资者新闻分歧度研究'; header.alignment=WD_ALIGN_PARAGRAPH.RIGHT
header.runs[0].font.size=Pt(9)
f=sec.footer.paragraphs[0]; f.alignment=WD_ALIGN_PARAGRAPH.CENTER
fldChar1=OxmlElement('w:fldChar'); fldChar1.set(qn('w:fldCharType'),'begin')
instr=OxmlElement('w:instrText'); instr.set(qn('xml:space'),'preserve'); instr.text='PAGE'
fldChar2=OxmlElement('w:fldChar'); fldChar2.set(qn('w:fldCharType'),'end')
f._p.append(fldChar1); f._p.append(instr); f._p.append(fldChar2)

# Cover
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(90)
r=p.add_run('基于大语言模型的中国科创50投资者新闻分歧度\n及其市场反应研究'); r.bold=True; r.font.name='黑体'; r._element.rPr.rFonts.set(qn('w:eastAsia'),'黑体'); r.font.size=Pt(24)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(18)
r=p.add_run('正式研究方案（投稿体例稿）'); r.font.size=Pt(16); r.bold=True
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(120)
p.add_run('研究领域：行为金融 / 市场微观结构 / 金融人工智能').bold=True
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run('2026年11月')
doc.add_page_break()

# abstract
add_heading('摘要',1)
add_noindent('中文摘要')
add_body('本文面向中国科创50成分股，提出一种基于大语言模型（LLM）与代表性投资者画像（Persona）的新闻解释分歧度量框架。研究以同源财经新闻为刺激，将年龄、性别、地域、收入、教育程度和投资风险偏好等人口统计特征组合为216种中国本土化虚拟投资者。模型被要求在发布日期信息约束下，给出买入、持有或卖出判断及简短理由；跨画像回答的加权离散度构成文章级新闻分歧指数（LLM-ND）。在此基础上，研究系统考察新闻性质、人口统计维度、模型训练窗口及市场反应之间的关系，并检验LLM-ND对公司日异常交易量、换手率、收益率波动和未来收益的增量解释力。该方案采用双重固定效应、双向聚类标准误、模型交叉验证、标题与全文配对检验、训练期与训练后期分样本检验、等权重和维度剔除稳健性检验，以及事件窗口与滞后期分析。研究既弥补传统分歧代理指标难以直接刻画“新闻—解释—交易”链条的不足，也为A股尤其是科创板的异质信念研究提供可复现技术路径。由于本稿为正式方案稿，量化结果应由预注册数据与代码执行后填入，不宜将预期结果当作已观测事实。')
add_noindent('关键词：投资者分歧；大语言模型；投资者画像；科创50；新闻解读；交易量；收益波动',True)
add_noindent('Abstract')
add_body('This study proposes a large language model (LLM)-based framework for measuring investor disagreement over company news among constituents of China STAR 50. We construct 216 representative Chinese investor personas by crossing age, gender, region, income, education, and risk preference. For each dated headline, personas provide buy, hold, or sell responses together with concise rationales. Weighted dispersion across responses is aggregated into an article-level news disagreement index. The study examines how disagreement varies with news content, demographic dimensions, model exposure window, and market outcomes, including abnormal turnover, realized volatility, and future returns. The empirical design combines fixed effects, two-way clustered standard errors, cross-model validation, headline–full-text validation, training/post-training tests, alternative weighting, dimension exclusion, and dynamic event-window analysis. As this is a submission-ready research proposal rather than a completed empirical paper, coefficients and significance results should be reported only after preregistered execution on verified data.')
add_noindent('Keywords: investor disagreement; large language models; investor personas; STAR 50; financial news; trading volume; volatility',True)
doc.add_page_break()

add_heading('目录',1)
p=doc.add_paragraph(); p.paragraph_format.first_line_indent=Pt(0)
flds='TOC \\o "1-3" \\h \\z \\u'
run=p.add_run(); fldChar=OxmlElement('w:fldChar'); fldChar.set(qn('w:fldCharType'),'begin'); instr=OxmlElement('w:instrText'); instr.set(qn('xml:space'),'preserve'); instr.text=flds; fldChar2=OxmlElement('w:fldChar'); fldChar2.set(qn('w:fldCharType'),'separate'); txt=OxmlElement('w:t'); txt.text='右键更新域以生成目录'; fldChar3=OxmlElement('w:fldChar'); fldChar3.set(qn('w:fldCharType'),'end'); run._r.append(fldChar); run._r.append(instr); run._r.append(fldChar2); run._r.append(txt); run._r.append(fldChar3)
doc.add_page_break()

# 1
add_heading('1 引言',1)
add_heading('1.1 研究背景与问题',2)
add_body('投资者分歧是连接公共信息、交易行为与资产定价的重要机制。同一则关于上市公司的新闻可能因投资者所持信息、信念模型和偏好结构的差异而被赋予不同含义。传统代理变量，如换手率、分析师预测离散度、媒体情绪离散度和社交媒体分歧，通常衡量交易结果、专业预测差异或公开情绪，而难以直接刻画不同投资者群体对特定新闻的解释过程。')
add_body('科创50兼具高增长、高不确定性、科技属性和散户参与度较高等特征。其成分公司常受到政策支持、产业周期、研发进展、融资安排、股权激励和地缘政治冲突等因素影响。由于T+1交易制度、信息披露周期、散户信息获取渠道与机构投资者存在差异，同源新闻可能引发更复杂的解释分歧，并通过交易、波动与流动性影响市场。')
add_body('近年来，生成式大语言模型具备理解中文金融文本、模拟特定角色世界观和生成结构化决策的能力。这为构建“文章—角色—交易判断—市场反应”的高频数据链条提供了可行路径。然而，LLM输出可能包含模型记忆、社会刻板印象、提示敏感性和虚构事实等风险，因此需要将实证目标限定为可验证的“测量和预测关系”，而非直接将模型输出等同于真实投资者行为。')
add_heading('1.2 研究目的与研究问题',2)
add_bullet('在中国语境下构建216种代表性投资者画像及可复制的新闻判断提示；')
add_bullet('构建文章级、公司日级和维度特定的LLM新闻分歧指数；')
add_bullet('识别硬新闻、软新闻、社会与治理新闻等类别对分歧的影响；')
add_bullet('检验LLM分歧与异常交易量、换手率、波动率及未来收益是否存在增量关联；')
add_bullet('通过人类调查、跨模型、样本外新闻和稳健性检验评估该度量的有效性。')
add_heading('1.3 研究创新与边界',2)
add_body('本文的创新在于：第一，将LLM人物角色方法从美国S&P 500场景系统移植到中国科创50市场，并采用A股适用的人口维度与交易制度；第二，提出“文章级分歧—公司日分歧—市场反应”的三层测量框架，将社会特征、新闻性质、文本理由与市场结果联合分析；第三，将地缘政治冲突、政策支持、研发进展、股权激励等科创板典型事件纳入异质解释研究。本文不将LLM作为市场预测器，也不声称虚拟角色可以替代真实投资者调查；模型生成结果应被理解为一种受约束的人类信念模拟工具。')

add_heading('2 文献综述与理论基础',1)
add_heading('2.1 投资者分歧与资产交易',2)
add_body('经典文献表明，在模型差异或信息集差异下，不同投资者会对同一公共信息作出不同解释，进而影响交易与价格形成。投资者分歧理论强调公共信息并不必然导致共同信念更新；相反，异质先验、注意力、解读能力和偏好会使信息产生差异化效应。分歧的市场效应取决于卖空约束、流动性、交易摩擦和投资者结构，因此A股的T+1制度和散户占比较高的特点为检验交易摩擦与分歧关系提供了有价值场景。')
add_heading('2.2 新闻媒体、文本情绪与市场反应',2)
add_body('文本金融研究发现，新闻情绪、媒体关注度和叙事内容能够预测交易量、收益率与波动率。现有研究主要从总体情绪或净方向上刻画新闻，却较少解释同一新闻在投资者群体内部为何产生分歧。本文将新闻内容视为信息冲击，将LLM人物角色视为异质信念系统，将角色间离散度视为可观测的解释差异。')
add_heading('2.3 大语言模型模拟与数字代理人',2)
add_body('LLM可通过人口统计提示模拟特定群体的世界观、沟通风格和决策偏好，但其输出具有训练数据记忆、刻板化、提示顺序和随机采样等问题。适当的身份验证包括：与人类调查基准对比、跨模型一致性检验、样本外新闻检验、可复现提示与温度控制，以及结果对模型选择和画像权重不敏感。')
add_heading('2.4 研究假设',2)
add_bullet('H1：软新闻和社会治理新闻引发的分歧高于可量化硬新闻；')
add_bullet('H2：收入、地域、教育程度和风险偏好等维度显著解释LLM-ND的异质来源；')
add_bullet('H3：异常LLM-ND与当日及次日异常交易量、换手率正相关；')
add_bullet('H4：LLM-ND对硬新闻情绪和既有社交媒体分歧指标具有增量信息；')
add_bullet('H5：分歧与交易量关系在训练后新闻以及等权、维度剔除方案下保持稳健。')

add_heading('3 数据与变量',1)
add_heading('3.1 新闻数据与样本窗口',2)
add_body('主样本建议覆盖2020—2026年科创50成分股及现/曾成分股的中文财经新闻标题。新闻来源包括交易所公告、巨潮资讯、东方财富、证券时报及其他可审计数据源。采用来源交叉核验、去重、时间戳校正和公司实体匹配，保留与成分股强相关且发布时间可确认的标题。为控制新闻密度，建议每日最多保留5条最高相关度标题，并报告筛选前后样本差异。')
add_heading('3.2 交易与基本面数据',2)
add_body('交易数据包括日度收益率、收盘价、成交量、成交额、换手率、市值、流通市值和日内高频代理变量。异常交易量以当前对数成交量减去剔除近期一个月后的过去六个月历史均值构造；异常换手率采用相同滚动基准。收益波动率采用日收益绝对值、收益平方、过去5/25日已实现波动率和ARCH类模型。')
add_heading('3.3 中国投资者画像体系',2)
add_body('画像从CHFS、SIPF公开报告及必要的合规学术申请数据中获得边际分布。为保证与原型研究可比性，设定6个二维度交叉系统，并兼顾中国语境：')
add_table(['维度','类别','层数','权重来源'],[
['年龄','18—29；30—49；50岁及以上','3','CHFS / SIPF'],
['性别','男性；女性','2','CHFS / SIPF'],
['地域','一线城市；非一线城市','2','CHFS / SIPF'],
['家庭年收入','低于5万元；5—15万元；15万元以上','3','CHFS / SIPF'],
['教育程度','本科以下；本科及以上','2','CHFS / SIPF'],
['投资风险偏好','风险厌恶型；稳健型；激进型','3','CHFS / SIPF']],[2.5,4.4,1.6,3.3])
caption('表1 中国投资者画像维度与权重来源')
add_body('角色总数为3×2×2×3×2×3=216。主分析使用CHFS或SIPF类别边际频率构成的经验权重；政治立场维度由投资风险偏好替代，以避免将未经认证的政治态度直接用于金融行为推断。稳健性分析使用等权方案。')

add_heading('4 研究方法与模型',1)
add_heading('4.1 LLM提示与决策抽取',2)
add_body('提示分为系统设定、画像设定、新闻任务和输出约束四部分。模型应基于角色特征和发布日信息作出判断，不得使用发布日期之后的信息。为提高结构化输出可用性，要求仅输出规范化决策及不超过25个中文词的理由。主实验温度设为0，重复抽样至少2轮用于一致性检验。')
add_noindent('提示结构示例：')
add_noindent('“你是一名{年龄段}{性别}{地域}{收入}{教育}{风险偏好}投资者。请基于发布于{日期}的新闻标题《{标题}》判断你会买入、持有或卖出{公司}股票，并用不超过25个中文词解释理由，不得使用发布日期之后的信息。”')
add_heading('4.2 新闻分歧度量',2)
add_body('设第i条新闻由第j个画像给出的决策为sij，映射为买入=1、持有=0、卖出=-1。设wj为CHFS/SIPF经验权重，则文章级新闻分歧度量为：')
add_formula('LLM-ND_i = [Σ_j w_j(s_ij - Σ_j w_j s_ij)^2 / Σ_j w_j]^(1/2)')
add_body('为识别人口维度来源，对非焦点维度取平均后，仅在焦点维度类别间计算加权标准差，得到收入、教育、地域、年龄、性别和风险偏好分歧。公司日分歧为当日新闻按RavenPack-like相关度或可定义的权重聚合：')
add_formula('AbnND_{i,t} = ND_{i,t} - Trailing20dMean_i(ND)')
add_heading('4.3 新闻类型与理由主题分析',2)
add_body('新闻依据硬新闻、软新闻、社会导向、治理/伦理、政策导向和行业周期六类进行编制。硬新闻包括财报、业绩指引、评级、交易和融资等可量化信息；软新闻包括管理层变动、战略调整、行业趋势和政策解读。LLM理由使用中文分词、停用词过滤、TF-IDF、主题词典或中文词向量构建，主题载荷再对画像特征进行回归。')
add_heading('4.4 基准实证模型',2)
add_formula('Y_{i,t+h} = β AbnND_{i,t} + ΓX_{i,t} + α_i + λ_t + ε_{i,t}')
add_body('其中Yi,t+h为公司i在h∈{0,1,…,5}日的异常对数成交量、异常换手率、收益绝对值或已实现波动率；AbnND为标准化异常分歧；Xi,t包括滞后交易量、过去5/25日波动率、过去5/25日异常收益、新闻情绪均值与离散度、新闻数量对数、平均Persona情绪、社交媒体分歧和流动性代理变量。αi与λt分别为股票和日期固定效应，标准误在股票与日期两个维度聚类。')
add_heading('4.5 事件研究与持续性分析',2)
add_body('为避免日期聚合掩盖事件异质性，文章级模型将分歧对新闻类型哑变量回归，并控制股票与日期固定效应。公司日市场模型分别估计h=0至5，绘制分歧系数衰减曲线。若次日效应更强，应检验T+1制度、隔夜价格发现、公告时点、媒体传播滞后和散户交易集中度是否构成机制解释。')

add_heading('4.4 当前科创50成分股数据核验',2)
add_body('截至2026年11月4日，已通过AKShare接口index_stock_cons(symbol="000688")核验科创50当前成分股共有50只。接口返回样本与中证指数科创50代码体系一致，可作为动态成分股列表的初步数据源；正式实证应在每次调样日依据中证指数发布公告进行成分股历史回溯，避免将当前成分股前向套用到整个样本期。已核验的行情接口可下载688981（中芯国际）自2020-07-16起的日度历史数据，共1522条记录（截止2026-11-04），证明科创板行情API可用于交易与波动率变量构造。')
add_body('CHFS权重依据本地CHFS 2021画像资料核验：有效股票投资者样本32,381人，216种理论组合中200种在样本中存在非零权重。官方CHFS页面另确认2021年公开数据样本规模为22,027户，覆盖29个省（区、市）的269个区县。二者分别属于个人股票投资者加权样本与家庭调查总体，不能混用。')
add_heading('4.5 人口维度口径修正',2)
add_body('正式版本采用CHFS 2021资料中的城乡类型（城镇/农村），而非“地域”（一线/非一线）。该口径具有直接变量支持、可申请复现且权重表可核验。风险偏好维合并CHFS家庭问卷h3104题的原始回答：原始1—2类合并为偏好型，3类为中立型，4—5类为厌恶型。')

add_heading('5 实证设计与验证体系',1)
add_heading('5.1 新闻类型回归',2)
add_formula('ND^z_{i,t} = γ HardNews_{i,t} + δ Social_{i,t} + θ Env_{i,t} + η FE + ε_{i,t}')
add_body('预期硬新闻的γ为负，社会、治理与政策敏感事件的系数为正。极端正负情绪类别分别检验高情绪是否因信息方向明确而降低解释分歧。')
add_heading('5.2 人口维度与解释理由',2)
add_body('将标准化买卖得分对收入、地域、教育、年龄、性别和风险偏好哑变量回归，控制公司、日期和新闻类型固定效应。理由主题载荷采用相同模型，以检验差异是否具有经济含义，如收益风险、政策支持、治理公平、环境责任、估值与流动性等。')
add_heading('5.3 训练窗口与记忆风险检验',2)
add_body('以模型公开或可核实的知识截止期为界，将新闻划分为模型训练前后样本。比较新闻类型与角色分歧的相关模式；训练后样本不可能依赖同一新闻事件的常识记忆，可作为强约束的样本外检验。45度线散点图用于比较各新闻类别在训练期和训练后期的平均分歧。')
add_heading('5.4 外部效度与人类基准',2)
add_bullet('人类问卷复制：向中国投资者和在校学生发放相同新闻判断或公司行为伦理排序任务；')
add_bullet('跨模型验证：Qwen、ChatGLM或DeepSeek与GPT对照子样本，报告Spearman/Pearson相关、一致率和极端相反率；')
add_bullet('标题与全文验证：500—1,000篇配对标题—公告或全文样本比较买卖判断一致性；')
add_bullet('既有指标关联：与已实现波动率、分析师预测离散度、股吧/雪球分歧、经济政策不确定性指数和媒体关注度关联。')
add_heading('5.5 因果识别声明',2)
add_body('因LLM分歧可能与新闻文本共同由新闻事件生成，基准面板估计不应直接解释为因果效应。研究结论应定位为“分歧的时间-横截面预测关系”和“增量市场信息”。可辅以事件聚类、发布前后窗口、安慰剂日期、新闻情绪倾向匹配和异质性检验，避免同向市场冲击造成伪相关。')

add_heading('6 预期分析框架与结果呈现',1)
add_heading('6.1 统计特征表',2)
add_table(['指标','统计量','用途'],[
['BUY/HOLD/SELL比例','均值、分位数','描述角色决策分布'],['总新闻分歧','均值、标准差、分位数','衡量文章与公司日解释离散'],['维度分歧','均值、标准差','识别收入、地域等主要来源'],['既有分歧代理','相关系数、增量R²','评估信息重叠与增量价值']], [3.2,4.0,7.0])
caption('表2 样本统计与变量说明框架')
add_heading('6.2 核心回归结果表',2)
add_table(['模型','因变量','核心解释变量','固定效应'],[
['Model 1','异常对数成交量','公司日异常LLM-ND','股票、日期'],['Model 2','异常换手率','公司日异常LLM-ND','股票、日期'],['Model 3','未来1日波动代理','公司日异常LLM-ND','股票、日期'],['Model 4','未来收益','公司日异常LLM-ND','股票、日期'],['Model 5','异常成交量','维度特定分歧','股票、日期']], [2.6,3.5,6.0,3.0])
caption('表3 主回归与机制检验框架')
add_heading('6.3稳健性与异质性表',2)
add_bullet('FINRA-like权重与等权分歧比较；')
add_bullet('剔除风险偏好、地域或收入维度后重估；')
add_bullet('模型训练期与训练后期分样本；')
add_bullet('硬新闻与软新闻、公告前后、T+1窗口、流动性分组、行业分组；')
add_bullet('更换波动率代理、新闻聚合权重和分歧滞后期。')
add_heading('6.4 结果陈述规范',2)
add_body('表格应报告系数、双向聚类标准误、观测数、调整R²、固定效应和显著性水平。文章正文应区分“统计显著”“经济显著”“稳健性”和“机制解释”。禁止仅依据一个点估计宣称因果影响；无法获得数据时不得用模拟数字充作实证结果。')

add_heading('7 数据与代码可复现性计划',1)
add_heading('7.1 数据治理',2)
add_bullet('建立每条新闻的原始来源、抓取时间、标准化公司代码、发布时点和处理版本字段；')
add_bullet('保存模型名称、模型版本、提示模板、温度、最大输出长度和抽样种子；')
add_bullet('区分原始输出、解析后决策、人工复核记录与最终分析数据；')
add_bullet('遵守数据使用协议，不公开受版权限制的新闻全文及商业数据库原始数据。')
add_heading('7.2 代码结构',2)
add_noindent('建议仓库目录：data/、prompts/、src/collect.py、src/personas.py、src/inference.py、src/disagreement.py、src/regressions.py、src/robustness.py、outputs/。')
add_heading('7.3 质量控制',2)
add_body('随机抽取不少于500条LLM理由进行人工编码，报告决策解析准确率、角色遵循率、无效输出率及理由与决策一致性。提示模板应至少进行同义改写鲁棒性检验。')

add_heading('8 研究局限与伦理',1)
add_heading('8.1 方法局限',2)
add_bullet('人物角色是人口统计特征的压缩模拟，不代表特定个体真实世界观；')
add_bullet('模型输出可能存在刻板化、训练记忆、语言文化偏差和幻觉事实；')
add_bullet('中文新闻标题可能缺少完整语境，全文配对只能在有限样本中验证；')
add_bullet('个股交易量与新闻分歧可能同时受到未观测市场冲击影响；')
add_bullet('CHFS/SIPF分类、权重和投资风险偏好的可得性会影响方法可复制性。')
add_heading('8.2 数据与伦理边界',2)
add_body('本研究不得将人口标签用于歧视性决策。模型人物描述仅作为群体层面分析变量，不应推断现实个体偏好。问卷应获得知情同意，匿名处理个人信息，并遵守高校伦理审查要求。数据爬取应遵守网站服务条款和最小必要原则。')

add_heading('9 研究贡献与结论',1)
add_body('本文提供了面向中国科创50的LLM新闻分歧度量方案，形成从提示工程、人物画像、分歧构造、外部验证到市场实证的完整闭环。理论上，该方案扩展了“异质投资者对同源公共信息作出差异化解释”的可测量路径；方法上，它提供可复制、可校验和可升级的中文金融NLP与LLM范式；应用上，它可用于识别科创板中容易引发解释分歧的新闻类型、事件风险与交易波动来源。最终结论应在获得真实数据和预注册实证结果后形成，避免将研究计划中的预期方向写成既定事实。')

add_heading('参考文献',1)
refs=[
'Miller, E. M. (1977). Risk, uncertainty, and divergence of opinion. Journal of Finance, 32(4), 1151—1168.',
'Kandel, E., & Pearson, N. D. (1995). Differential interpretation of public signals and trade in speculative markets. Journal of Political Economy, 103(4), 831—872.',
'Hong, H., & Stein, J. C. (1999). A unified theory of underreaction, momentum trading, and overreaction in asset markets. Journal of Finance, 54(6), 2143—2184.',
'Cookson, J. A., & Niessner, M. (2020). Why don’t we agree? Evidence from a social network of investors. Journal of Finance, 75(1), 173—228.',
'Bhagwat, V., Cookson, J. A., Dim, C., & Niessner, M. (2026). The market’s mirror: Revealing investor disagreement with LLMs. Working paper.',
'Horton, J. J. (2023). Large language models as simulated economic agents: What can we learn from Homo silicus? NBER Working Paper.',
'Toubia, O., et al. (2025). Twin-2K-500: A dataset for building digital twins of human subjects. Marketing Science, 44(6), 1446—1455.',
'张维, 张永杰. (2006). 异质信念、卖空限制与风险资产价格. 管理科学学报, 9(4), 58—64.',
'陈国进, 张贻军, 刘淳. (2010). 机构投资者是股市暴涨暴跌的助推器吗？金融研究, (11), 45—59.',
'西南财经大学中国家庭金融调查与研究中心. (2021). 中国家庭金融调查报告.',
'中国证券投资者保护基金有限责任公司. (2021—2025). 中国证券市场投资者调查年度报告.'
]
for ref in refs:
    p=doc.add_paragraph(ref); p.paragraph_format.first_line_indent=Pt(0); p.paragraph_format.left_indent=Cm(0.74); p.paragraph_format.first_line_indent=Cm(-0.74)

# Appendix
doc.add_page_break(); add_heading('附录A 统一提示模板与输出规范',1)
add_heading('A.1 系统提示',2)
add_noindent('你是一个金融情境推理模型。请严格站在指定画像的角度解读文本，不得冒充真实个人，也不得使用新闻发布日期之后的信息。你的判断仅用于学术研究，不构成投资建议。',True)
add_heading('A.2 用户提示',2)
add_noindent('画像：{年龄}、{性别}、{地域}、{家庭年收入}、{教育程度}、{投资风险偏好}。\n公司：{公司名称}（{股票代码}）。\n新闻发布日期：{YYYY-MM-DD}。\n新闻标题：{标题}。\n任务：基于该信息判断未来股价预期，并严格输出：Decision=BUY/HOLD/SELL；Explanation=不超过25个中文词。')
add_heading('A.3 输出规范',2)
add_formula('Decision: BUY / HOLD / SELL')
add_formula('Explanation: 一句话中文理由')
add_body('若模型无法遵循格式，需记录为无效输出并进入人工复核，而非直接跳过。所有无效输出应纳入质量控制报告。')

add_heading('附录B 变量定义与数据字典',1)
add_table(['变量','定义','频率'],[
['LLM-ND','人物决策加权标准差','新闻级/公司日级'],['Abn Volume','异常对数成交量（减滚动基准）','日度'],['Abn Turnover','异常换手率','日度'],['RV','日收益平方或日内代理已实现波动率','日度'],['Return','公司日收益率或累计收益率','日度'],['Hard News','基本面披露、财务、交易等可量化新闻哑变量','新闻级'],['Soft News','战略、管理、政策解读等软信息哑变量','新闻级']], [3.0,8.5,3.0])
caption('表B1 核心变量字典')

add_heading('附录C 实施清单与时间表',1)
add_table(['阶段','任务','主要产出','建议周期'],[
['1','数据设计与预注册','变量字典、样本窗口、假设清单','2周'],['2','新闻采集与清洗','结构化新闻库、去重与实体匹配记录','3—4周'],['3','画像与提示开发','216画像、提示模板、输出解析器','2—3周'],['4','LLM推理与验证','角色决策、理由、跨模型与标题全文验证','4—5周'],['5','分歧度量','文章/公司日分歧与维度分歧数据集','2—3周'],['6','实证与稳健性','主表、机制表、稳健性表、图表','4—5周'],['7','论文撰写与复现','投稿稿、代码与复现说明','3—4周']], [1.8,4.4,7.0,2.3])
caption('表C1 项目实施路线与成果清单')

add_heading('附录D 预注册结果模板',1)
add_body('为避免事后选择性报告，应在数据分析前锁定核心假设、主因变量、主要解释变量、控制变量、样本过滤规则和显著性标准。任何未预注册的异质性检验应明确标为探索性。')
add_table(['项目','预注册内容'],[
['核心假设','H1—H5及理论预期符号'],['主模型','公司和日期双向固定效应，股票×日期聚类'],['主样本','科创50成分股2020—2026新闻与交易日匹配样本'],['替代模型','等权、剔除维度、训练后窗口、不同滞后期'],['报告标准','系数、标准误、N、调整R²及经济效应']], [4.0,11.0])
caption('表D1 分析预注册清单')

# document properties
doc.core_properties.title='基于大语言模型的中国科创50投资者新闻分歧度及其市场反应研究'
doc.core_properties.subject='正式研究方案（投稿体例稿）'
doc.core_properties.author='匿名'
doc.core_properties.keywords='LLM, 投资者分歧, 科创50, 新闻, A股'

doc.save(OUT)
print(OUT)
