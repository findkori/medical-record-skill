# 入库：加入新的病历或检测报告

以后每次有新文件（新的化验单、影像报告、会诊信、出院小结、系统导出、照片），都走这个流程。第一次处理一个人的全部资料，也是走这个流程，只是一次入库的文件比较多。

文件夹和命名规则见 [naming.md](naming.md)。

## 入口

把新文件放进这个人的 `patients/p<NNN>/inbox/`，然后告诉助手："p<NNN> 的 inbox 里有新文件"。

- 是新的人，或者还没有 `patients/` 文件夹：先按下面"新的人"建好文件夹。
- 不知道属于谁的文件，先问用户，不猜。
- 可以一次放很多个文件，格式不限：PDF、扫描件、照片、Word、导出包。
- 有密码的文件，处理时向用户要密码。密码不写进任何文件。

## 新的人

第一次给某个人整理资料时：

1. 还没有 `patients/` 的，先问用户放在哪里，说明完整路径，等用户同意再建；同时按 [templates/roster.md](templates/roster.md) 建 `patients/roster.md`（病人总表）。
2. 取总表里的下一个编号 `p<NNN>`（用过的不再分配），说明完整路径 `patients/p<NNN>/` 再建。
3. 按 [naming.md](naming.md) 第 1 节建子文件夹：`inbox/`、`source/`、`records/`、`analysis/`、`present/`、`verify/`、`work/`。
4. 按模板写：`profile.md`（[templates/profile.md](templates/profile.md)，先填用户告诉你的，其余在阶段一补）、`source/SOURCES.md`（[templates/sources.md](templates/sources.md)）、`verify/INDEX.md`（[templates/verify-index.md](templates/verify-index.md)）、`README.md`（[templates/patient-readme.md](templates/patient-readme.md)，填上完整路径）。
5. 在总表里加一行。
6. 想用版本库管理的，在这个人的文件夹里单独建一个，把 `work/` 和 `catalog.json` 以外的东西纳入；里面是真实的个人和医学资料，不加远程、不推送，除非用户明确要求并知道后果。
7. 用 [tools/build_catalog.py](tools/build_catalog.py) 生成 `catalog.json`。然后让用户把文件放进 `inbox/`，按下面的步骤入库。

## 步骤

### 1. 登记

对 inbox 里的每个文件：

1. 算 SHA-256。如果和 `source/SOURCES.md` 里已有的源文件完全相同，告诉用户这个文件已经入过库。文件留在 inbox，不删。
2. 按入库顺序分配源文件编号 `S<NN>`。
3. 快速看一下内容，确定这几项：内容日期或范围、类型、专科、机构、页数、文字层还是扫描、语言、是否加密。
   - 系统导出、几百页的合集，不读完全部页面往往看不出最早和最晚的内容日期（最早的一页可能是后面的扫描附件）。这时先把全部页面浏览一遍（只读原件，不改名、不移动），按 `naming.md` 4.1 节定下日期范围，再做第 2 步归档。
4. 在 `source/SOURCES.md` 里追加一行：编号、规范文件名、原文件名、SHA-256、上面这几项、入库日期，状态写"入库中"。

### 2. 归档

1. 按 `naming.md` 第 4 节改名，从 `inbox/` 移到 `source/`。
2. 设为只读（Windows：`attrib +R`；macOS/Linux：`chmod a-w`）。
3. 原文件的字节不改：不压缩、不去水印、不改元数据。

### 3. 转化

按 [stage1-convert.md](stage1-convert.md) 的第 2–7 步处理**这次新入库的源文件**：

1. 读原件。
2. 去重：和已有记录比对，用 `records/index.csv`、记录文件和 `records/pages/` 里的内容摘要，不打开旧的源文件。
3. 翻译。
4. 生成记录文件。
5. 更新 `index.csv`、页面去处表 `records/pages/S<NN>.csv` 和 `problems.csv`。
6. 重新生成 `merged/`。

新记录从现有最大编号往后接着编，旧记录的编号和文件不动。

### 4. 核对和封存

1. 按阶段一第 8 步核对新记录（模型核对，再跑备用检查），结果写进 `SOURCES.md` 的"核对记录"。
2. 确认这个源文件的页面去处表 `records/pages/S<NN>.csv` 每页都有一行、每页都有一句内容摘要。以后核对完整性、给新文件去重，都靠它和 `index.csv`，不用再打开源文件。
3. `SOURCES.md` 里状态改成"已封存"，写上生成了哪些记录（例如 `R0256–R0263`）。
4. 清空 `work/`，只留 `work/identifiers.json`（见阶段一第 9 步）。

从这时起，这个源文件就不再读取，见下面"源文件封存规则"。

### 5. 汇报

告诉用户：

- 新入库了哪些文件，生成了多少条记录，覆盖什么日期。
- 有没有重复或看不清的地方。
- **值得注意的新内容**：带 `NEW-DX`、`ABN`、`CRIT`、`MED-CHG` 标记的记录各列一句话。有 `CRIT` 的放在最前面。

### 6. 更新下游

- 新记录会影响阶段二的报告：新化验会改变趋势，新诊断会改变分组。列出报告里受影响的章节，问用户要不要现在更新阶段二和阶段三；只影响一个具体问题时，可以只做一次定向分析（见 `stage2-targeted.md`）。
- 更新阶段二时，只重做受影响的部分；趋势表要用全部记录重新算。

### 7. 提交版本

用 [tools/build_catalog.py](tools/build_catalog.py) 重新生成这个人的 `catalog.json`，和这次的改动一起提交。用版本库管理的话，这次入库提交一次，说明写"入库 S<NN>：<类型> <日期>，<N> 条记录"。

## 源文件封存规则

- 源文件只在入库那一次读取：提取内容、核对。封存以后，分析、写报告、做网页、给新文件去重，都只用 `records/`（含 `records/pages/`）。
- 格式化数据里发现疑点（例如某个数值可疑、某页可能漏了）时，先在 `verify/` 登记（见 [verify.md](verify.md)），告诉用户，**用户同意后**按 `index.csv` 找到源文件和页码，只看那几页。结果记在 `SOURCES.md` 的"复核记录"里，需要改的就修正记录文件，并同步更新索引、页面去处表和合并文件。
- 源文件不改名（入库那次除外）、不移动、不删除、不覆盖。
