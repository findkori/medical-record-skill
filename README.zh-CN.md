<p align="center"><img src="docs/media/icon.png" width="112" alt="Kori 图标"></p>
<h1 align="center">Kori</h1>
<p align="center">一个给 AI 助手用的 skill：把一家人的真实病历，<br>整理成看得懂、能追溯的记录和报告。</p>
<p align="center">
  <a href="README.md">English</a> ·
  <a href="https://findkori.com">官网</a> ·
  <a href="https://findkori.com/#demo">在线演示</a> ·
  <a href="#安装">安装</a>
</p>
<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="许可证：Apache-2.0"></a>
  <img src="https://img.shields.io/badge/agent%20skill-Claude%20Code-8a63d2" alt="Claude Code 的 agent skill">
  <img src="https://img.shields.io/badge/node-%E2%89%A518-339933" alt="Node.js 18 或更新">
  <img src="https://img.shields.io/badge/python-3-3776ab" alt="Python 3">
</p>

<p align="center"><a href="https://findkori.com/#demo"><img src="docs/media/overview-zh.png" width="760" alt="一位虚构病人的报告：一句话总结、三项关键化验变化、带记录编号的要点"></a></p>
<p align="center"><sub>一位<b>虚构</b>病人的报告，来自<a href="https://findkori.com/#demo">在线演示</a>。每一条要点都能追回记录编号。</sub></p>

Kori 让你的 AI 助手按一套固定流程处理真实病历：扫描件、照片、PDF、医院导出的文件，什么语言都行。助手先把它们**转化**成一次就诊或一份结果一条的记录，再**分析**成两份报告——一份给本人和家属看，用日常的话写；一份给医生看——需要时再**展示**成网页、PDF，或者你要的别的形式。

适合手里攒了一叠化验单和出院小结的家人：下次复诊前，弄清楚哪些指标变了、哪些还没弄明白、该问医生什么。

所有资料都留在你自己的电脑上。Kori 给的是和医生沟通用的参考，不是诊断。

## 转化 → 分析 → 展示

每个阶段只用上一个阶段的输出。后面发现前面有遗漏或错误，就回到那个阶段修正，再往下重新生成。

<p align="center"><img src="docs/media/flow-zh.png" width="720" alt="三个阶段的输入和输出，以及入库、定向分析和待核对清单"></p>

| 阶段 | 输入 | 输出 |
| --- | --- | --- |
| **一、转化** | 原始医疗文档，格式不限、语言不限 | 规范命名、封存的原件 `source/`；每条记录一个文件的 `records/`，带总索引，能追到原件第几页 |
| **二、分析** | `records/` 和个人基本资料 | 非专业版和专业版两份报告：全部化验的趋势、衍生指标（eGFR、FIB-4 等）、每个病的来龙去脉、参考诊断（包括罕见病）、治疗选项、独立复核 |
| **三、展示** | 两份报告，或某次定向分析的结果 | 只在你要时做：网页、PDF、给医生的单页摘要……形式由你决定 |

以后有新文件，走**入库**：放进 `inbox/`，助手去重、转化、核对、封存，再问你要不要更新分析。只想问一个问题（"她的肾功能是不是在变差？"），就做一次**定向分析**，结果单独存放，不打乱主报告。

## 趋势经得起推敲

化验按趋势看，每家实验室单独看。两次结果的差别要超过这项化验正常的生理波动（参考变化值 RCV）才算真的变了；一直在正常范围内、但多年朝一个方向走的，也会单独列出来。计算由一个小脚本完成，同样的输入每次算出同样的数字。

<p align="center"><img src="docs/media/trends-zh.png" width="720" alt="eGFR 三年从 80 降到 48，标出正常范围和分期界线"></p>

## 发现问题就登记，不藏在脚注里

两份记录说法不同、某个数值看着不对、实验室换了方法……助手会在这个人的 `verify/`文件夹里单独登记一条：两种说法并列、各自的出处、为什么要紧、报告暂时怎么处理，再按从易到难写好你可以照着做的核对步骤。报告里依赖这条的内容都标"未确认"。

<p align="center"><img src="docs/media/verify-zh.png" width="720" alt="待核对事项 V01：同一天两份血钾 5.9 和 4.6，并列出处、为什么要紧、怎么核对"></p>

## 每一步都能核对

- **能追溯。** 每条记录写明出自哪个源文件第几页；报告里每个判断都写明依据的记录编号（`R0047`）或参考文献。
- **原件封存。** 源文件改名、设为只读，核对完就封存。以后只用格式化的记录；要回看原件，先问你。
- **不删减。** 用药、化验、影像、就诊、手术、过敏原样保留，不概括、不四舍五入，翻译时也一样。
- **对外先问。** 推送、上传、发布之前，先说明发到哪里、谁能看到，等你同意。
- **省上下文。** 每个人的文件夹里有一份 `catalog.json`，助手先读它，只打开要用的那几行。
- **不代替医生。** 给的是参考和可以带去问医生的问题，不改动正在进行的治疗。

## 46 秒看完整个流程

<p align="center"><a href="https://findkori.com/#video"><img src="docs/media/video-poster-zh.png" width="640" alt="宣传视频：46 秒看完整个流程"></a></p>
<p align="center"><sub><a href="https://findkori.com/#video">在 findkori.com 上看视频</a></sub></p>

## 安装

需要：安装器要 [Node.js](https://nodejs.org/) 18 或更新版本和 [git](https://git-scm.com/)；三个辅助脚本要 Python 3（只用标准库）。

```bash
npx -y github:findkori/medical-record-skill
```

装到 `~/.claude/skills/medical-record`，[Claude Code](https://claude.com/claude-code)会在这里找到它。新开一个会话就能用。

用别的 AI 助手，就用 `--agent` 指定。每个助手从自己的文件夹读 skill：

```bash
npx -y github:findkori/medical-record-skill --agent codex      # Codex（~/.agents/skills）
npx -y github:findkori/medical-record-skill --agent detected   # 这台电脑上找到的所有助手
```

`--agent` 可以填 `claude`、`codex`、`gemini`、`cursor`、`copilot`、`opencode`、`windsurf`、`qwen`、`trae`、`kimi`、`agents`（共用的 `~/.agents/skills` 文件夹）和 `detected`，多个用逗号隔开。不在这个列表里的助手，用下面的 skills 命令行工具。

| 命令 | 作用 |
| --- | --- |
| *再运行一次同一条命令* | 更新到最新版 |
| `… --agent <名字>` | 装给别的助手（见上） |
| `… --link <文件夹>` | 热部署：skills 目录链接到本地副本，改了马上生效 |
| `… --project` | 装到当前项目里（例如 `.claude/skills/`），而不是你的用户文件夹 |
| `… --dir <skills 文件夹>` | 装到别的 skills 文件夹 |
| `… --status` | 看装了什么 |
| `… --uninstall` | 卸载 |

安装器只替换或删除自己装的东西；目标位置已有别的文件夹时会停下，加 `--force` 才替换。

**其他安装方式**

- 作为 Claude Code 插件：先运行 `/plugin marketplace add findkori/medical-record-skill`，再运行 `/plugin install medical-record@findkori`。以后用 `/plugin marketplace update findkori` 更新。
- 用 [skills 命令行工具](https://github.com/vercel-labs/skills)（认识约 60 种 AI 助手）：`npx skills add findkori/medical-record-skill -g -a <助手>`，例如 `-a codex`；不加 `-a` 会让你从列表里选。

### 给帮人安装的 AI 助手

如果用户把这个页面的链接发给你，让你装这个 skill：

1. **先检查软件。** 运行 `node --version`（要 18 或更新）和 `git --version`。缺了或版本太旧，先用一句大白话告诉用户要装什么、为什么，再用系统的包管理器装：
   - Windows：`winget install --id OpenJS.NodeJS.LTS -e` 和 `winget install --id Git.Git -e`
   - macOS：`brew install node git`（没有 Homebrew 就用 [nodejs.org](https://nodejs.org/) 和 [git-scm.com](https://git-scm.com/) 的安装包）
   - Linux：用发行版的包管理器，例如 `sudo apt install nodejs npm git`

   装完开一个新终端（或刷新 PATH）再检查一次。完全没有终端（网页聊天）就直接说明装不了，请用户看 [findkori.com 的安装说明](https://findkori.com/#install)。
2. **装给你自己**：运行 `npx -y github:findkori/medical-record-skill --agent <你的名字>`，名字从上面 `--agent` 的列表里选（`claude` 是默认值，可以不写）。你不在列表里，就运行 `npx -y github:findkori/medical-record-skill --agent agents`，或者用 skills 命令行工具加 `-a <你的名字>`。以 Codex 为例：`npx -y github:findkori/medical-record-skill --agent codex`。新对话里还是看不到这个 skill，可能是你的版本读别的文件夹：旧版 Codex 读 `~/.codex/skills`，就加 `--dir ~/.codex/skills` 再装一次。
3. **开一个新对话。** skill 只在会话开始时加载。你能自己开新对话（会话）就直接开，在新对话里继续；开不了就具体告诉用户怎么开（例如点"新对话"按钮，或退出再重新启动命令行工具）。
4. **在新对话里问用户从哪开始**：想整理谁的病历、文件现在放在哪。用户可以怎么说，见[怎么用](#怎么用)。

## 怎么用

像平常一样对助手说话。它先弄清楚资料放在哪、这个人做到哪一步、你的项目有什么设置，再按任务只读需要的那份说明。

| 你说 | 会发生什么 |
| --- | --- |
| "这是我妈这几年的化验单和出院小结，帮我整理一下。" | 入库和阶段一：先说明要在哪个完整路径建文件夹，等你同意；原件归档封存，逐页提取成记录，拿不准的地方列出来。 |
| "做一份全面分析，一份我看得懂的，一份给医生的。" | 阶段二：化验趋势和衍生指标，查用药、罕见病，独立复核，写成两份报告。 |
| "她的肾功能是不是在变差？" | 定向分析，结果放在 `analysis/targeted/T01_…/`，写清对全面分析有什么影响。 |
| "下周复诊，做成网页，打印一份带去。" | 阶段三：先问给谁看、什么形式，推荐做法再动手，做完检查。 |
| "我翻到原件了，血钾写的是 4.6。" | 关闭这条待核对，修正记录，按影响重跑表格和报告。 |

每个人一个编号文件夹，路径里不出现姓名。

```
patients/
  roster.md        病人总表：编号、姓名、进度
  p001/
    README.md      给你看的入口：东西在哪、怎么回复
    catalog.json   给助手的快速索引
    profile.md     基本资料和背景
    inbox/         新文件放这里
    source/        原件归档，封存只读
    records/       每条记录一个文件、总索引、页面去处表
    analysis/      两份报告；targeted/ 放定向分析
    present/       网页、PDF ……
    verify/        待你核对的事项
```

## 文档

安装时只装 [`skills/medical-record/`](skills/medical-record/) 这一个文件夹；这个页面、图片和安装器留在 GitHub 上。流程文档用中文写；助手用你的语言回复，阶段一的记录默认用英文。

| 文件 | 内容 |
| --- | --- |
| [SKILL.md](skills/medical-record/SKILL.md) | 入口：先弄清什么，每种任务读哪份 |
| [overview.md](skills/medical-record/overview.md) | 三个阶段、文件夹结构、贯穿所有阶段的规则 |
| [intake.md](skills/medical-record/intake.md) · [stage1-convert.md](skills/medical-record/stage1-convert.md) | 新的人、新文件、转化 |
| [stage2-analyze.md](skills/medical-record/stage2-analyze.md) · [stage2-targeted.md](skills/medical-record/stage2-targeted.md) | 全面分析、定向分析 |
| [stage3-present.md](skills/medical-record/stage3-present.md) | 显示规则和输出步骤；[样板网页](skills/medical-record/templates/site/README.md) |
| [verify.md](skills/medical-record/verify.md) | 待核对清单 |
| [naming.md](skills/medical-record/naming.md) | 文件夹树、文件名、编号 |
| [tools/](skills/medical-record/tools/) | `check_records.py`、`calc_labs.py`、`build_catalog.py` |

## 许可证

[Apache License 2.0](LICENSE)。许可证不授予使用 Kori 名称和 logo 的权利。`skills/medical-record/references/biovar-ricos2014.csv` 里的生物学变异数值版权归原作者（Ricós 等），见 [NOTICE](NOTICE)。

Kori 给的是和医生沟通用的参考材料，不是诊断，不能代替医生的意见。

问题和反馈：[feedback@findkori.com](mailto:feedback@findkori.com) · [findkori.com](https://findkori.com)
