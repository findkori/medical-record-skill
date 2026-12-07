---
name: medical-record
license: Apache-2.0
description: Organize a person's or a family's real medical records end to end. Archive and convert source documents (PDFs, scans, photos, exports, any language) into traceable structured records; analyze them into a plain-language report and a clinician report (lab trends, derived indices, differential and rare-disease checks, treatment options); answer targeted questions; register contradictions and suspicious values for the user to check; and, only when asked, present the results in whatever form the caller chooses. Use when the user wants to sort, digitize, review, analyze or present medical records, lab results or a medical history, add new medical files, or ask a question about a person whose records are kept this way.
---

# 医疗记录：转化 → 分析 → 展示

把一个人（或一家人）的真实病历整理成可追溯的格式化数据，做成两份分析报告，需要时再按调用者要的形式展示。所有说明都在这个文件夹里，这里只告诉你先读什么。

## 先弄清三件事

1. **资料放在哪。** 每个人一个文件夹，放在一个 `patients/` 文件夹下（结构见 [naming.md](naming.md)）。用户已经有这个结构的，先读 `patients/roster.md` 找到这个人；还没有的，按 [intake.md](intake.md) 的"新的人"来：先说明要建在哪个完整路径，等用户同意再建。
2. **这个人做到哪一步。** 先读他文件夹里的 `catalog.json`（快速索引），再看 `verify/INDEX.md` 里还有没有待核对事项。只打开要用的文件和章节。
3. **调用方自己的设置。** 用户的项目如果有自己的设置文件（例如 `AGENTS.md`、`CLAUDE.md`），按它来：装了哪些工具、版本库怎么管、用什么语言。这个 skill 不假设本机路径、工具或账号。

## 按任务读

| 要做的事 | 读 |
|---|---|
| 了解整体流程和规则 | [overview.md](overview.md)（"贯穿所有阶段的规则"每次都要守） |
| 文件夹结构、命名、编号 | [naming.md](naming.md) |
| 第一次整理，或有新文件 | [intake.md](intake.md)，然后 [stage1-convert.md](stage1-convert.md) |
| 做全面分析 | [stage2-analyze.md](stage2-analyze.md)、[references/analysis-checklists.md](references/analysis-checklists.md) |
| 回答一个具体问题 | [stage2-targeted.md](stage2-targeted.md) |
| 发现矛盾、可疑数值、数据偏移（任何阶段） | [verify.md](verify.md) |
| 调用者要展示（网页、PDF 或别的） | [stage3-present.md](stage3-present.md)；样板网页见 [templates/site/README.md](templates/site/README.md)，不是默认 |

## 最要紧的几条（全文见 overview.md）

- 用真实资料，医学内容不删减、不概括；每个判断都能追回记录编号和原件页码。
- 源文件入库后封存，以后只用 `records/`；要回看原件，先问用户。
- 上传、发布、推送、删除、安装软件之前先问用户。密码和令牌不写进任何文件。
- 发现问题就在 `verify/` 登记，主动提醒用户，写清怎么核对。
- 给的是参考意见和可以拿去问医生的问题，不是诊断，不改动正在进行的治疗。
- 回复用户用用户的语言；阶段一的格式化数据默认用英文（便于术语编码），用户可以另定。

## 给人看的介绍

介绍、演示、视频和安装方法不随 skill 安装。用户问"这是什么、怎么装、怎么更新"时，给链接：GitHub 页面 <https://github.com/findkori/medical-record-skill>（中文 <https://github.com/findkori/medical-record-skill/blob/main/README.zh-CN.md>），官网 <https://findkori.com/>（English <https://findkori.com/en/>）。

## 工具

每一步都由模型直接读、直接写。[tools/](tools/) 里只有三个通用脚本，只用 Python 3 标准库：`check_records.py`（核对记录，只读）、`calc_labs.py`（化验公式和趋势）、`build_catalog.py`（生成 `catalog.json`）。读 PDF、做 OCR 用调用方手边的工具。
