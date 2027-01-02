# AGENTS.md · 三国志王道天下 配将工作台

供任何 AI 会话 / 工具使用的工作协议。本项目是《三国志·王道天下》通用配将图鉴工作台（公开仓库，不含个人账号明细；唯一匿名聚合派生为 `data/personal_sample.json`，白名单见 `data/meta.json`）；数据正本在 `data/*.json`，口径以 `data/meta.json` 为准。

## 会话开工协议

1. 先读 `data/meta.json`（`data_convention` / `pending_user_screenshots`），配将、数据问答再读对应 data 文件，不靠记忆或脑拍；开工用 `python scripts/look.py` 一条命令取齐所需切片（`list` 列条目名），不逐文件多轮读取。
2. 数据源优先级：游戏内截图（唯一硬数据，`verified=true`）> TapTap 官方攻略 > 二手攻略（`verified=false`）；冲突以实机为准。缺数据直说，写入 `meta.pending_user_screenshots` 或向维护者要截图，不脑补数值。
3. 同一批 data 或模板改动全部落盘后，在项目目录运行一次 `python scripts/build.py`（不逐条改逐条跑）；校验失败先修，不提交带病状态。
4. 回复用中文；只在项目目录内改动，范围只改点名项，不可逆操作先确认。

## 命令

- 构建 + 校验：`python scripts/build.py`（Python 3，无第三方依赖；只读公开 data（含匿名派生 `personal_sample.json`，不读 `personal/` 个人档）；输出 `配将工作台.html` 并打印计数）
- 只读取数：`python scripts/look.py list`（列条目名）；`python scripts/look.py meta:data_convention,pending_user_screenshots generals:赵云,曹仁 fit:赵云 personal:teams`（按名/键一次输出所需切片，只读不改文件）
- 本地预览：浏览器直接打开 `配将工作台.html`；改 UI 用临时截图核对，不落盘保存截图基线
- 仓库无 npm / `verify` 入口；全局 pre-push 对本仓库不跑检查，Pages workflow 会在 CI 重跑 `python3 scripts/build.py`

## 数据口径

- 武将：1 级初始面板 + 成长（不看当前等级；新武将默认 20 级，1 级初始面板按 20 级面板 − 成长×19 反推，旧将 1 级初始面板按 2026-12-31 修正（原记录为 Lv10 面板，按 −成长×9 回推））；自带战法记 Lv1 与 Lv10 全文（2027-01-02 战报补录 20 将按战报面板 −成长×(Lv−1) 反推 1 级初始面板，自带 Lv1 待补、verified=false）。主公专长 10 条：初始可选前 5 个、后 5 个按主线第 18/20 章解锁（`unlock` 字段）；10 条专长均录 Lv1/Lv10 全文与效果标签/类型/战法概率/射程/目标/适用兵种（全兵种）；主公不设默认面板（顶层 `cost` / `tags` / `stats` 为 null），面板/将御值/标签/适性随所选专长变化（每个专长 option 带 `cost` / `tags` / `stats`），options 不存 `current` / `unlocked` 个人进度。
- 战法：只记名品 / 上品，不记良品；不记归属、给谁学、等级；Lv1 / Lv10 全文（2027-01-02 战报补录 30 本缺 Lv1 与品质、另补 2 本名品 冲垒逐王 / 烈气御侮缺 Lv1，verified=false 待补）；含 `role` 定位标签数组（词表：单体输出 / 群攻输出 / 持续伤害 / 控制 / 削弱 / 治疗 / 防护 / 增益 / 召唤 / 反击 / 驱散，build 校验）。
- 装备：不绑武将，只记特技不记属性（`equipment.specials`）；配装给谁带什么特技，并写属性方向建议（武力/统率/智力），不写未录的具体装备属性值。
- 攻略：只存总结、要点与来源链接，不存原文；区分 官方 / 玩家 / 二手 / 实机 可信度。
- 术语单独 `glossary.json`（通用定义，不绑武将）；兵种单独 `troops.json`；新术语先补录或标待核，不脑补。
- 武将缘分：`mechanics.json` rules `id=bonds`，`value` 按缘分名分组 `{members, need, effect}`（need 为激活人数 2 或 3）；术语表收「缘分」；已录 10 组；未列缘分与超过激活人数是否强化待核实。
- `lineup_notes.json`：配将思路条目（`categories` + `notes[{id, category, title, points, refs, verified}]`）；`refs` 用 `mechanics:<id>` / `guides:<id>` / `tactics:<名>`，`verified=false` 标「待实测」。
- `pvp_lineups.json`：PVP 阵容图鉴，只收录 9 篇 TapTap 玩家二手攻略写到的阵容（非官方结论、非对局统计，图鉴本身不写使用率/胜率/登场率）；仅三人齐全条目按三人组合（排序后）去重、多来源并列保留原文阵容名 / 梯度位次 / 主将写法；缺项标「原帖未列」，成员不足 3 人标 `incomplete` 且不计入收录口径汇总；兵种分类按原帖兵种记录或阵容名归类（未写明留空）；成员 / 战法不在 `generals.json` / `tactics.json` 时纯文本标「库中暂无」，不脑补。
- 天梯榜（工作台 nav「天梯」）：配队排行只收三人齐全完整阵容，按各攻略原文梯度名次排（同三人多来源取最小）；其余按攻略收录篇数（同一攻略去重）排序、同数并列标「未入梯度榜」，仅代表收录热度不代表强度；武将 / 战法榜为收录频次榜、非强度榜；均注明玩家整理非官方、不出现使用率/登场率。`data/personal_sample.json` 唯一含个人来源（由本地 `personal/export_sample.py` 从个人战报派生匿名聚合，白名单：配队/武将/战法名称与场次/胜平负/伤害/治疗（updated_at 为数据更新日）；不含昵称/同盟/部队名/坐标/对局日期/等级/红度；`build.py` 校验白名单）：攻略榜命中条目（≥2 场）挂「个人样本」副指标，未命中条目进个人样本区（复用本地六榜口径，不参与攻略榜排序）。
- `fit.json` 判读 `pinned > inferred`：`pinned` 已确认推荐置顶（`source` 为「已确认推荐」），`inferred` 为 AI 推断带理由与置信度，按 `confidence` 高→中→低排序（同档保持原序）。
- 配将契合只看卡能力与机制（1 级初始面板+成长、适性、定位标签、自带/战法全文、属性受益、功能定位、类型、体系联动、阵营/兵种齐心、战法结算序）；等级、铜币、战法槽解锁/当前装配、战法等级、当前兵种/御值上限、章节进度、主公专长解锁状态（10 条专长全按可选评估）等外在进度不作判断与否决项（后续可补）。
- 配将台为通用单页草稿（浏览器 localStorage key `sgz_lineup_draft_v1`）：无个人档；御值上限固定按 20 显示合计（不计分）；3 个战法槽全开；主公专长可在草稿内切换（10 个专长；初始未选，显示「专长未选」并提示先选；选定后配将台按所选专长取将御值/标签参与御值合计、阵位匹配与评价；图鉴主公卡固定展示 3/5 御、标签随专长、适性 8 优/2 良、专长可选 10 个战法，详情列全 10 专长（各带 `cost`/`tags`/1 级面板与 Lv1/Lv10 全文），不按所选专长切换、不显示雷达与 Lv50 推算；两处均不设默认专长面板）；阵型 6 格见 `mechanics.formation_grid`，主将默认后列。
- 一键评价（不接 AI）100 分制：兵种适性 20 / 同兵种大类 20 / 阵营齐心 15 / 战法契合 30（6 槽×5：pinned 5、inferred 4、未标注中性 2.5、专属条件不满足 0、空槽 0）/ 主将与阵位 15（主将已设且在后列 8 + 阵位与定位匹配 7）；装备特技只提示不计分；提示词由内嵌数据本地拼装。
- 数据文件改动保持原有格式与行尾，只改点名条目，尽量小 diff。
- 不内嵌游戏图片（头像 / 战法 / 兵种用文字牌），构建不读取图片目录。

## 文件地图

- `data/meta.json`：口径、待确认、来源与作废项
- `data/generals.json` / `tactics.json` / `troops.json` / `equipment.json` / `glossary.json` / `mechanics.json` / `guides.json` / `fit.json` / `lineup_notes.json` / `pvp_lineups.json` / `personal_sample.json` / `mechanics_web.json`：公开库（`pvp_lineups.json` 为 PVP 阵容图鉴；`personal_sample.json` 为个人战报匿名聚合派生；`mechanics_web.json` 为机制外网来源与摘要存档）
- `personal/`（可选，本地，已 gitignore）：个人档（`personal.json`、`personal_battles.json`、`reports/`、`personal_battles.py`、`personal_battles_report.py`、`export_sample.py`）；不参与构建、不进公开仓库（`export_sample.py` 仅本地生成 `data/personal_sample.json`）
- `src/workbench.template.html`：工作台模板（单文件内嵌 CSS / JS，数据占位符 `/*__EMBED_DATA__*/`）
- `scripts/build.py`：构建 + 校验（fit 引用、guides id 与字段 / https 链接、lineup_notes schema 与 refs、pvp_lineups schema / 来源 / members、personal_sample 白名单与计数、equipment.specials、tactics.role 词表与模板 ROLES 一致性）
- `scripts/look.py`：只读取数助手（按文件名与条目名/键一次输出所需 data 切片，不改文件）
- `配将工作台.html`：构建产物（入库，双击即开）
- `.github/workflows/pages.yml`：push `main` 部署 GitHub Pages

## 提交与部署

- 单人仓库：直接提交 `main`、不走 PR；一个批次一个 commit；暂存只加本批路径（禁止 `git add -A` / `git add .`，暂存后 `git diff --cached --stat` 复核）。
- 提交与推送需维护者一次明确授权；未授权时只改文件不提交。
- push `main` 自动触发 `.github/workflows/pages.yml`：`python3 scripts/build.py` → `配将工作台.html` 复制为 `_site/index.html` → 部署 Pages；推送后核查 run 与线上页。
- 线上地址：<https://lpangfei.github.io/sanguozhi-wangdao-workbench/> 。仓库公开、不含个人账号明细（`personal/` 已 gitignore；公开 data 中唯一含个人来源的是匿名聚合派生 `personal_sample.json`，白名单与校验见上）。
- 不碰其他项目；不往 data 写未核实数值。
