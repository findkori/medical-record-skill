# 个人医疗记录：归档、分析与展示

这个文件夹是通用流程，不含任何个人信息，作为 skill 分享；入口是 [SKILL.md](SKILL.md)。本机的具体设置（路径、已装工具、会话规则、版本库）写在调用方项目自己的设置文件里。

## 安装

需要 Node.js 18 或更新版本和 git（npx 从 GitHub 取代码时要用）。装到当前用户的 `~/.claude/skills/medical-record`：

```
npx -y github:findkori/medical-record-skill
```

- **更新：** 再运行一次同一条命令。装好或更新后，新开的会话就会用上新版。
- **热部署（改了马上生效）：** 手边有这个 skill 的本地副本（例如自己维护的版本库）时，加 `--link <本地副本文件夹>`，skills 目录会链接到那个文件夹，改动立刻生效，不用重装。
- 其他选项：`--project`（装到当前项目的 `.claude/skills/`）、`--dir <skills 文件夹>`、`--status`、`--uninstall`。安装器只替换或删除自己装的东西；目标位置已有别的文件夹时会停下，加 `--force` 才替换。
- 仓库是私有的时候，运行的机器要能用 git 访问这个仓库。

## 三个阶段

| 阶段 | 输入 | 输出 | 说明文档 |
|---|---|---|---|
| **阶段一：转化** | 一个人的原始医疗文档（PDF、扫描件、照片、导出文件，任何语言） | 源文件归档 `source/`；格式化数据 `records/`：每条记录一个文件，统一成一种语言，有总索引，能追溯到原件页码 | [stage1-convert.md](stage1-convert.md) |
| **阶段二：分析** | `records/` 和 `profile.md` | 非专业版和专业版两份综合分析报告，包括：<br>· 全部化验的深度分析和趋势<br>· 病情的前因后果和目前阶段<br>· 参考诊断意见（含罕见病和接近临界点的潜在问题）<br>· 治疗选项，以及世界各地的费用和疗效<br>· 建议<br>独立疾病和相关疾病分开总结 | [stage2-analyze.md](stage2-analyze.md) |
| 阶段二补充：**定向分析** | 已有的 `records/`、`analysis/tables/`，加一个具体问题（分析方案或可疑事项） | 针对这个问题的结果，单独存放在 `analysis/targeted/T<NN>_…/`，写明对全面分析的影响 | [stage2-targeted.md](stage2-targeted.md) |
| **阶段三：展示** | 阶段二的报告，或定向分析的结果 | 只在调用者要时做。流程只规定显示规则和输出步骤；做成网页、PDF 还是别的，用什么版式和工具，由调用者决定。带一个样板网页作示范，不是默认 | [stage3-present.md](stage3-present.md) |

以后有新文件，走 **入库** 流程：[intake.md](intake.md)。新文件放进 `inbox/`，经过归档、转化、核对、封存进入 `records/`，再按需要更新阶段二和阶段三。

每个阶段只用上一个阶段的输出。发现前面有遗漏或错误，就回到那个阶段修正，再往下重新生成。

## 每个人的文件夹

完整的文件夹树和命名规则见 [naming.md](naming.md)。概要：

```
patients/
  roster.md     # 病人总表：编号、姓名、各阶段进度
  p<NNN>/       # 每人一个文件夹，按顺序编号，路径里不出现姓名
    README.md     # 给用户的入口：东西在哪、怎么看、怎么回复
    catalog.json  # 给 agent 的快速索引：先读它，再只打开要用的文件和章节
    profile.md    # 基本资料和背景
    inbox/        # 入口：新文件放这里
    source/       # 源文件归档，规范命名，入库后只读、不再读取
    records/      # 格式化数据：每条记录一个文件 + index.csv 总索引 + 合并阅读版
    analysis/     # 阶段二报告；targeted/ 放定向分析
    present/      # 阶段三展示：每个展示单元（main、T<NN>）一个文件夹
    verify/       # 待核对事项：发现的问题单独登记，提醒用户核对
    work/         # 临时文件，不进版本库，封存时清空（只留编号遮盖清单）
```

## 贯穿所有阶段的规则

1. **源文件封存。** 源文件入库时按规范改名、设为只读，提取和核对完就封存，以后不再读取。分析、报告、网页、给新文件去重，都只用 `records/`。发现疑点需要回看原件时，先问用户，再按索引只看那几页。见 [intake.md](intake.md) 的"源文件封存规则"。
2. **医学内容必须真实、完整。** 用药史、化验、影像、就诊、手术、过敏和背景资料原样保留，不删减、不概括、不四舍五入，翻译时也一样。资料越真实，用户越能拿结论和医生准确沟通，帮助及时、准确地治疗。
3. **每个结论都能追溯。** 每条记录标明出自哪个源文件第几页；阶段二报告和阶段三的展示里，每个判断都用记录编号（`R0001`）标明依据，外部来源附链接。
4. **统一命名。** 源文件、记录文件、编号、类型和专科代号都按 [naming.md](naming.md)。
5. **对外先问。** 上传或发布到任何外部服务（版本库远程、网页托管等）之前，说明发到哪里、谁能看到，等用户同意。网页搜索和术语查询只用医学术语，不需要带姓名。
6. **先读索引，只取要用的。** 处理一个人的任何事情，先读他文件夹里的 `catalog.json`，再按它只打开要用的文件和行号范围，不把整个文件夹或整份报告读进上下文；上下文留给和用户交流、做分析。改了 `analysis/`、`verify/`、`present/` 或 `records/` 之后重新生成它。
7. **告诉用户东西在哪。** 每个人的文件夹根目录放一份 `README.md`（模板 [templates/patient-readme.md](templates/patient-readme.md)），写完整路径、想看什么打开哪个文件、核对完怎么回复；新建文件夹、有了新输出或新的待核对事项时同步更新。回复里提到用户要看的文件，写完整路径。
8. **发现问题就登记、提醒核对。** 任何阶段发现矛盾、可疑数值或数据偏移，都在 `verify/` 单独登记一条，主动提醒用户，并写清怎么一步步核对。见 [verify.md](verify.md)。
9. **不代替医生。** 给的是参考意见和可以拿去和医生讨论的问题，不是诊断，也不改动正在进行的治疗。

## 模板

- [templates/roster.md](templates/roster.md)：病人总表
- [templates/profile.md](templates/profile.md)：个人基本资料和背景
- [templates/sources.md](templates/sources.md)：来源登记表
- [templates/record.md](templates/record.md)：记录文件和合并阅读版的格式
- [templates/report.md](templates/report.md)：阶段二报告格式（两个版本）
- [templates/patient-readme.md](templates/patient-readme.md)：每个人文件夹的入口说明（给用户看）
- [templates/verify.md](templates/verify.md)：一条待核对事项；[templates/verify-index.md](templates/verify-index.md)：待核对清单
- [templates/site/](templates/site/)：阶段三的一个样板网页，示范一种展示效果，不是默认，也不强制使用；用法和数据格式见它自己的 README.md

## 工具

每一步都由模型直接读、直接写，不依赖针对某种文件格式或某个病人的脚本。只有三个通用脚本，都只处理我们自己的统一格式：

- [tools/check_records.py](tools/check_records.py)：只读 `records/`，机械地再查一遍记录、索引、页面去处表是否一致完整（阶段一第 8 步）。不生成、不修改任何文件。
- [tools/build_catalog.py](tools/build_catalog.py)：生成每个人的 `catalog.json` 快速索引（文件说明、表格行数和列名、文档各节行号、待核对事项）。不收一级标题（可能带姓名），不收 `source/` 原件、`work/`、`inbox/`。
- [tools/calc_labs.py](tools/calc_labs.py)：阶段二的公式计算。只读模型整理好的 `analysis/tables/` 表格，算出衍生指标（eGFR、FIB-4 等）和化验趋势（斜率、RCV），保证同样的输入每次算出同样的数字。

## 模型和算力

流程不指定用哪个模型、什么推理强度。模型会更新换代，每一步用什么由调用时的实际环境决定：调用者能用哪些模型、子代理，就按任务的难度分配（例如独立复核交给另一个代理）。文档里不写具体的模型名。

## 参考资料

- [references/ai-diagnosis-methods.md](references/ai-diagnosis-methods.md)：AI 找出疑难病、罕见病和早期风险的方法，以及本流程借鉴了哪些
- [references/analysis-checklists.md](references/analysis-checklists.md)：阶段二的核对清单：衍生指标、模式库、用药审查、发现清单、独立复核
- [references/biovar-ricos2014.csv](references/biovar-ricos2014.csv)：常用化验项目的个体内生物学变异（CVi，Ricós 2014 表），用来算 RCV；项目代号和计算脚本一致
  - **出处和版权：** 数值摘自 Ricós C 等整理的生物学变异数据库 2014 年版（Desirable biological variation database specifications，发布在 [Westgard 网站](https://www.westgard.com/clia-and-quality-regulation-requirements/quality-requirements/biodatabase1.html)；数据库的方法见 Ricós C et al. Current databases on biological variation: pros, cons and progress. Scand J Clin Lab Invest 1999;59:491–500）。数值的版权归原作者，这里只摘了算 RCV 常用的几十项，每行都注明出处。
  - 这份表是备选：较新的数值先查 [EFLM 生物学变异数据库](https://biologicalvariation.eu/)（见 stage2-analyze.md 第 3 步），查到的写进这个人的 `analysis/tables/biovar.csv`，并在 `source` 列写明。

## 许可证

Apache License 2.0，全文见 [LICENSE](LICENSE)，版权和第三方数据说明见 [NOTICE](NOTICE)。许可证不授予使用 "Kori" 名称和 logo 的权利。`references/biovar-ricos2014.csv` 里的数值不在这个许可证范围内，版权归原作者（见下面"参考资料"）。
