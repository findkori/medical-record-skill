# 文件夹和命名规范

本地病历管理的统一规则：

- 每个人一棵文件夹树。
- 源文件和格式化数据分开存放，都按同一套医疗命名规范命名。
- 格式化数据通过索引指回源文件的具体页码。
- 源文件入库后封存，分析只读格式化数据。

## 1. 每个人的文件夹树

所有人放在 `patients/` 下，每人一个文件夹，按顺序编号：`p001`、`p002`……三位数字，用过的编号不再分配给别人。路径里不出现姓名。编号和姓名的对应写在 `patients/roster.md`（病人总表，模板 [templates/roster.md](templates/roster.md)），总表也列出每个人做到哪个阶段。归档的旧版本放在 `archive/`，文件名以编号开头，例如 `p001_run1_<日期>.zip`。

```
patients/
  roster.md                   # 病人总表：编号、姓名、各阶段进度
  p<NNN>/
    catalog.json                # 给 agent 的快速索引：每个文件是什么、表格行数和列名、文档各节的起止行号、待核对事项的状态；由 tools/build_catalog.py 生成，只在本地用
    README.md                   # 给用户的入口：文件夹完整路径、想看什么打开哪个文件、核对完怎么告诉助手（模板：templates/patient-readme.md）
    profile.md                  # 基本资料：姓名、性别、出生日期、居住史、家族史、生活习惯（模板：templates/profile.md）
    inbox/                      # 入口：新文件放这里，入库后移走，平时是空的（见 intake.md）
    source/                     # 源文件归档：入库后只读、不再读取
      SOURCES.md                # 来源登记表（模板：templates/sources.md）
      S01_<日期>_<类型>_<专科>_<机构>.pdf
    records/                    # 格式化数据（阶段一输出），分析只读这里
      index.csv                 # 记录总索引：每条记录一行，指向记录文件和源文件页码
      problems.csv              # 问题（诊断）代号表
      pages/S<NN>.csv           # 页面去处表：源文件每页一行（去处、记录编号、一句话摘要），给核对和以后去重用，不用再打开旧源文件
      <YYYY>/<YYYY-MM-DD>_<类型>_<专科>_<记录编号>.md
      merged/record_<起始年>-<结束年>_part<NN>.md / .pdf   # 按时间合并的阅读版，由记录文件生成
    analysis/                   # 阶段二：report-lay.md、report-pro.md（报告语言写的原稿，以它为准）
      tables/                   # 阶段二的表格：模型整理的 labs.csv、meds.csv、vitals.csv、biovar.csv 等；计算脚本生成的 derived.csv、lab_trends.csv；模型填写的 derived-extra.csv、patterns.csv、med-review.csv、findings.csv
      review.md                 # 阶段二的独立复核记录
      targeted/                 # 定向分析（见 stage2-targeted.md）
        INDEX.md                # 定向分析登记表
        T<NN>_<YYYY-MM-DD>_<kebab-topic>/   # plan.md、tables/、result.md、review.md
    present/                    # 阶段三展示（见 stage3-present.md）
      INDEX.md                  # 输出登记表
      main/                     # 全面分析的输出；里面放什么、怎么命名，由所选的做法决定
      T<NN>/                    # 定向分析的输出
    verify/                     # 待核对事项：发现的矛盾、可疑数值、数据偏移，每条一个文件，提醒用户核对（见 verify.md）
      INDEX.md                  # 待核对清单，开头写位置和使用说明（模板：templates/verify-index.md）
      V<NN>_<发现日期>_<kebab 题目>.md
    work/                       # 临时文件：页面图片、草稿（不进版本库；封存时清空，只留 identifiers.json 编号遮盖清单）
```

## 2. 通用写法

- 只用 ASCII：字母、数字、`-`、`_`、`.`。不用空格，不用中文。人名不进文件名和文件夹名，人由 `p<NNN>` 编号区分。
- 字段之间用 `_`，字段内部用 `-`。
- 日期用 ISO 8601：
  - 完整日期写 `YYYY-MM-DD`。
  - 只知道年月写 `YYYY-MM`，只知道年写 `YYYY`。
  - 日期范围写 `<起>--<止>`，例如 `2001-03--2010-08`。
- 代号用大写，例如 `LAB`、`NEPH`。机构简称用小写 kebab，例如 `city-general-hospital`。

## 3. 编号

| 编号 | 格式 | 规则 |
|---|---|---|
| 源文件 | `S01`、`S02` … | 按入库顺序分配，永不重复使用 |
| 记录 | `R0001`、`R0002` … | 按入库顺序分配。一旦分配就不改动、不重排；报告和网页都用它引用记录 |
| 定向分析 | `T01`、`T02` … | 按开始顺序分配，永不重复使用。文件夹名 `T<NN>_<开始日期>_<kebab 题目>`，例如 `T03_2026-12-10_thyroid-trend` |
| 待核对事项 | `V01`、`V02` … | 按发现顺序分配，永不重复使用。文件名 `V<NN>_<发现日期>_<kebab 题目>.md`，例如 `V01_2026-12-04_sodium-128-vs-138`；关闭后也保留 |
| 问题 | 2–8 个大写字母，例如 `HTN`、`T2DM` | 每人一张表 `records/problems.csv`，对应 SNOMED CT 概念 |

记录编号不按日期排序。以后加入更早的病历时，新记录拿新编号；排序靠日期，不靠编号。

## 4. 源文件命名

```
S<NN>_<内容日期或范围>_<类型>_<专科>_<机构简称>.<扩展名>
```

例子：

- `S01_2001-03--2010-08_EXP_FAM_example-family-clinic.pdf`：家庭医生诊所导出的整份病历
- `S03_2026-12-10_LAB_LAB_example-lab.pdf`：一张化验单
- `S04_2026-12-15_IMG_RAD_example-imaging-centre.jpg`：一张影像报告照片

日期写的是文件**内容**的日期（就诊日、报告日），不是扫描日或导出日；合集写最早到最晚的内容日期。导出日记在 `SOURCES.md`。原始文件名也记在 `SOURCES.md` 里，文件本身只保留规范名。

### 4.1 内容日期怎么定

同一个文件，不管谁来做、做几次，都要得出同一个日期。按下面的规则取：

1. **算哪些日期：** 文件里每一个**带日期的医疗条目**：就诊和病程记录、化验/影像/病理报告、会诊信、处方、测量记录（血压、体重等）里的每一行、病历摘要（问题清单、用药、过敏、疫苗）里自带日期的条目。
2. **不算哪些日期：** 出生日期；扫描、打印、导出、传真页眉页脚的日期；正文里提到的既往史日期（例如"2009 年诊断"这种叙述）；预约、复诊、计划中的未来日期；报告里的"上次检查日期"这类引用。
3. **整个文件都算：** 包括和其他源文件或本文件其他页重复的页面。文件名描述的是这个文件本身，不是它生成了哪些记录。所以不能拿 `index.csv` 里这个源文件的记录日期来推：重复页的记录挂在别的源文件上，而且摘要条目不一定单独成记录，两种做法会得出不同的起止日期。
4. **起止：** 取上面这些日期里最早和最晚的一个。合集写到月（`YYYY-MM--YYYY-MM`）；单份文档写完整日期（`YYYY-MM-DD`）。只知道年月或年的条目，按它已知的部分参与比较。
5. **什么时候定：** 入库时、改名归档之前（见 `intake.md` 第 1 步）：看完全部页面再定，大的合集先把内容提取到 `work/` 再定。完整的起止日期（精确到日）和取到它的页码写进 `SOURCES.md` 的"内容日期"一栏，例如 `2016-03-14（第 31 页，测量记录）至 2025-10-02（第 1 页）`，方便以后核对。
6. **封存后不改名：** 以后发现日期定错了，不改文件名（文件名已经被索引和页面去处表引用），在 `SOURCES.md` 的复核记录里写明正确的日期和原因。

## 5. 格式化记录命名

```
records/<YYYY>/<YYYY-MM-DD>_<类型>_<专科>_<记录编号>.md
```

例子：`records/2001/2001-06-12_CON_GI_R0042.md`

每条记录开头有一段元数据（格式见 [templates/record.md](templates/record.md)），写明类型、专科、问题代号、医疗标记和源文件页码。诊断标签放在元数据里，不放进文件名，因为诊断以后可能会改，而文件名要保持稳定。

记录日期的取法：

- 用记录本身的日期（就诊日、报告日、采样日），不用扫描日、打印日或传真日。
- 没有内容日期的总结页（例如 EMR 导出里的病历摘要、测量记录汇总），用导出日期，并在 Notes 里写明"日期为导出日期，不是内容日期"。
- 只知道年月或年时，文件名照样要完整日期：用该月或该年的第一天，元数据 `date` 写实际知道的部分，并在 Notes 里说明。

## 6. 类型代号

对应的 LOINC 文档类型供参考，便于和其他系统对接。

| 代号 | 含义 | LOINC 文档类型（参考） |
|---|---|---|
| `ENC` | 就诊记录、病程记录 | 11506-3 Progress note |
| `CON` | 会诊信、专科意见 | 11488-4 Consult note |
| `REF` | 转诊信 | 57133-1 Referral note |
| `LAB` | 化验报告 | 11502-2 Laboratory report |
| `IMG` | 影像报告（X 光、超声、CT、MRI） | 18748-4 Diagnostic imaging study |
| `PATH` | 病理报告 | 11526-1 Pathology study |
| `PROC` | 检查和操作记录（内镜、活检等） | 28570-0 Procedure note |
| `OP` | 手术记录 | 11504-8 Surgical operation note |
| `ED` | 急诊记录 | 34878-9 Emergency medicine note |
| `DIS` | 出院小结 | 18842-5 Discharge summary |
| `RX` | 处方 | 57833-6 Prescription for medication |
| `MED` | 用药清单 | 10160-0 History of medication use |
| `IMM` | 疫苗接种 | 11369-6 History of immunization |
| `ADM` | 行政文件、传真封面、预约通知 | — |
| `EXP` | 多份文档的合集或系统导出（只用于源文件） | — |
| `OTH` | 其他 | — |

## 7. 专科代号

| 代号 | 专科 | 代号 | 专科 |
|---|---|---|---|
| `FAM` | 家庭医生、全科 | `IM` | 内科 |
| `CARD` | 心内科 | `NEPH` | 肾内科 |
| `GI` | 消化科 | `HEP` | 肝病科 |
| `END` | 内分泌科 | `HEM` | 血液科 |
| `ONC` | 肿瘤科 | `PULM` | 呼吸科 |
| `NEUR` | 神经科 | `PSY` | 精神科、心理 |
| `RHEU` | 风湿免疫科 | `ID` | 感染科 |
| `ALLG` | 过敏科 | `DERM` | 皮肤科 |
| `GYN` | 妇产科 | `URO` | 泌尿科 |
| `ORTH` | 骨科 | `SURG` | 普外科及其他外科 |
| `ENT` | 耳鼻喉科 | `OPH` | 眼科 |
| `DENT` | 口腔科 | `PED` | 儿科 |
| `GER` | 老年科 | `REHAB` | 康复、理疗 |
| `ANES` | 麻醉科 | `EM` | 急诊科 |
| `RAD` | 放射、影像科 | `LAB` | 检验科 |
| `PATH` | 病理科 | `PHARM` | 药房 |
| `TCM` | 中医 | `UNK` | 不明 |

需要新代号时追加到这张表里，已有的代号不改。

## 8. 医疗标记

医疗标记写在每条记录元数据的 `flags` 里，也写进 `index.csv`，方便筛选：

| 标记 | 含义 |
|---|---|
| `ABN` | 有异常结果：化验超出参考范围，或影像有异常发现 |
| `CRIT` | 有危急值，或原件标了紧急 |
| `NEW-DX` | 这个问题代号在这个人全部记录里最早出现的那条记录（按日期，不按入库顺序）。健康维护类代号不标。以后入库了更早的记录，标记移到更早的那条上 |
| `MED-CHG` | 开始、调整或停止用药 |
| `ALLERGY` | 记录了过敏或不耐受 |
| `HOSP` | 住院相关 |
| `ILLEG` | 有看不清的地方 |
| `TRANS` | 有翻译的段落 |
| `DUP` | 和另一条记录内容重复，但保留了（原因写在记录里） |

## 9. 索引：从格式化数据指回源文件

`records/index.csv` 每条记录一行，列如下：

```
rid,date,type,spec,institution,clinician,title,problems,flags,file,source,pages,intake
R0042,2001-06-12,CON,GI,Example General Hospital,Dr. A. Example (Gastroenterology),Gastroenterology consult,DYSP;T2DM,ABN;NEW-DX,2001/2001-06-12_CON_GI_R0042.md,S01,31-33,2011-01-05
```

- `problems`、`flags` 有多个值时用 `;` 分隔。
- `clinician` 统一写成 `Dr. <名> <姓> (<专科>)`，没有医生的写机构或部门。原件上的签名写法照录在正文里；同一个人有多种写法时，在 `profile.md` 的医生对照表里列出。
- `file` 是相对于 `records/` 的路径。
- `source` 和 `pages` 指向源文件里的页码。要找原件，用 `source` 到 `source/SOURCES.md` 里查文件名。
- `index.csv` 必须和记录文件的元数据一致。它是元数据的汇总，由模型按记录文件写；改了记录文件就同步改索引，内容以记录文件为准。
- 翻译、合并、重复的说明写在记录文件里，索引只放可以用来筛选的字段。
