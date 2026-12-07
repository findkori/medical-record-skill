# 记录格式

格式化数据有两种文件：

- **记录文件**：每条记录一个文件，是主数据，放在 `records/<YYYY>/`。
- **合并阅读版**：由模型按记录文件按时间拼出来，放在 `records/merged/`，方便从头到尾阅读和打印。不要手改合并版，要改就改记录文件，再重新生成。

## 记录文件

文件名：`<YYYY-MM-DD>_<类型>_<专科>_<记录编号>.md`（见 `naming.md`）

```markdown
---
rid: R0042
date: 2001-06-12            # 只知道年月写 2001-06，并在 notes 里说明
type: CON                   # naming.md 第 6 节
spec: GI                    # naming.md 第 7 节
institution: <机构全名>
clinician: Dr. <名> <姓> (<专科>)   # 统一写法，见 naming.md 第 9 节
title: <原件标题或简短描述>
problems: [DYSP, T2DM]      # records/problems.csv 里的代号
flags: [ABN, NEW-DX]        # naming.md 第 8 节
source: S01
pages: [31, 32, 33]
also_in: ["S02 p.8"]        # 重复出现的其他出处，没有就写 []
language: en
translated_from: null       # 有翻译时写原语言
intake: 2011-01-05
---

# 2001-06-12 · Consult letter · Gastroenterology · <机构>

Notes: <翻译、看不清、原件错漏、日期不全、保留重复的原因；没有就写 —>

<正文：照原件的内容和结构完整转录（需要时翻译）。原件是自由文本的，放在 ```text 代码块里照录。>

<化验结果用这张表：>

| Test | Result | Unit | Reference range | Flag |
|---|---|---|---|---|
| | | | | H / L / — |

<开药、调药、停药用这张表，每次一行，不要合并：>

| As written | Generic (ingredients) | Also known as | Strength / form | Dose | Route | Frequency | Duration / qty / repeats | Action | Reason | Response / adverse effects | Instructions |
|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | e.g. od (once daily) | | start / increase / decrease / switch / stop | | | |
```

## 合并阅读版

文件名：`record_<起始年>-<结束年>_part<NN>.md`（和同名 `.pdf`）

```markdown
# Medical record — <姓名>

| | |
|---|---|
| Sex | <性别> |
| Date of birth | <出生日期> |
| Residence | <城市, 省/州, 国家>（多个城市时按时间列出） |
| Covers | <起始日期> to <结束日期> |
| Part | <NN> of <总份数> |
| Records | <N> (R…, R…) |
| Generated | <生成日期>, from records/ |

## Summary lists (as of <结束日期>)

### Active problems
- <问题>（<代号>）— first recorded <日期>（<记录编号>）

### Current medications
- <原件写法> = <通用名>（also known as <所有别称>）<规格> <每次剂量> <途径> <频率（全称）> — since <日期>（<记录编号>）

### Allergies and intolerances
- <过敏原> — <反应>（<记录编号>）

## Records

<按日期排列的每条记录：标题行 + 元数据摘要（编号、类型、专科、机构、医生、来源页码、标记）+ 正文>
```

## 规则

- 记录按日期从早到晚排列；同一天按就诊 → 检查 → 结果 → 处方。
- 日期统一写成 `YYYY-MM-DD`；原件只有年月的写 `YYYY-MM`，并在 Notes 里注明。
- 开头的 Summary lists 只是索引，每一项都标明出自哪条记录。
- 正文的医学内容照原件保留，不删减、不概括、不四舍五入；原件的错漏照录，在 Notes 里说明。
