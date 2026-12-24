# RimTAE（RimworldTextureAlignEditor）· 角色贴图对齐编辑器

**RimTAE**（全称 **RimworldTextureAlignEditor**）是一个**纯本地、零安装、跨系统**的角色分层贴图对齐工具：在浏览器里对「躯干 / 衣服 / 头面部 / 头发」等整张 512×512 贴图做**整图等比缩放 + 整体平移**，并可为**任意选中的图层**调整**透明度**，实时看到游戏里的合成效果；还能把角色目录及其贴图存成浏览器内存档，下次一键读取（衣服不导入）。调好后可导出调整参数、PNG、修改包 ZIP，或直接写回贴图文件夹。

> 只做整张图片的等比缩放、整体平移与整体透明度调整，**不做局部变形、拉伸或补画**。所有处理都在本机浏览器 / Python 里完成，不上传任何贴图。界面支持右上角 `Language: ZH / EN` 一键切换中英文。

![RimTAE 编辑器界面（右上角 Language: ZH / EN）](docs/screenshot.png)

## 功能一览

- **打开即用**：`index.html` 单文件，原生 HTML/CSS/JS，无 CDN、无外部字体、无构建步骤、无后端；双击 `file://` 就能用，也能直接放 GitHub Pages。
- **中英双语界面**：右上角 `Language: ZH / EN` 切换整页语言（按钮、面板、页签、画布参考线文字、状态栏、提示与确认框全部翻译），默认中文，选择保存在浏览器 `localStorage`，任何电脑打开都可用。
- **项目预设**：内置 RimWorld mod《超限科技：百倍核心》的 `OT_OverlimitResearcher` 预设（512×512，正面/侧面/背面 × 躯干/头面部/头发 共 9 张角色贴图 + 可选的衣服 `Outfit` 层；自 R128 起实验服是独立衣物，放在 `Textures/Things/OT/Apparel/OT_LabCoat` 的 3 张 `OT_LabCoat_{south,east,north}.png`，用「导入衣服」载入；含双语标签）；支持自定义画布、视角、图层、合成偏移、文件名规则及 `titleEn / subtitleEn / labelEn` 英文文案，可导入 / 导出 / 恢复内置预设。
- **多种加载方式**：「加载文件夹」（自动过滤 `backup_*`、`.git`、`__MACOSX`、AppleDouble 等重复或垃圾文件）；手动多选贴图；「**导入衣服**」把衣服贴图导入 `Outfit` 图层（任意文件名、自动识别正面/侧面/背面视角、任意尺寸按原比例居中放入 512 画布，只替换衣服层、不影响其它图层已调好的位置）；导入之前导出的调整 JSON 继续编辑。支持 PNG / WebP / JPEG，输出统一为 PNG。
- **只动整张图**：在画布上拖动图层 = 整图平移；拖右下角小方块或滑杆 = 整图等比缩放（50%–150%）；也可输入「整图中心 X/Y」偏移（逻辑 px）；方向键微调、Shift+方向键加速、撤销 / 重做、单层重置。
- **选中层透明度（任意图层）**：在「游戏合成」中选中任意已加载图层后，可用「选中层透明度」滑杆把该层调成 0–100%（步进 1%），支持逐视角独立设置、撤销 / 重做与单层重置；合成画面、人物着装预览、单层预览、导出 PNG / ZIP 与 `apply_adjustments.py` 写回都会应用同一透明度（100% 为原始不透明外观）。透明度会写入调整 JSON 的 `opacity`（0–1）字段，旧版 JSON 缺省视为 1。
- **角色存档与上次角色（本机浏览器内部）**：「角色存档（角色目录）」卡片可把当前角色目录名、角色贴图（Body / Head / Hair，不含衣服）的内部副本、**每层的位置 / 缩放 / 透明度调整**以及当前视角 / 选中层保存在本机浏览器（IndexedDB）。「存储当前」建立存档（名称可自定义，留空默认用角色目录名）；每条存档可「读取」（恢复 9 张角色贴图及上次调整后的状态，衣服不导入）、「重命名」（只改软件内显示名称，不改真实文件夹）、「删除」（只删 RimTAE 内部存档，不删真实文件夹或贴图）。勾选「默认读取上一次编辑的角色（衣服不导入）」后，编辑会自动保存，下次打开 `index.html` 直接恢复到上次修改后的位置、大小、透明度与视角；取消勾选则空白启动。
- **人物着装预览**：顶部有「人物着装预览」只读大图视图，右侧还有常驻的「人物着装预览」卡片——按游戏内绘制顺序 Body → Outfit → Head → Hair 实时合成当前视角，自动聚焦人物；勾选框「显示衣服（Outfit）」可一键对比穿 / 不穿外套。在「游戏合成」里拖动 / 缩放 / 切视角后预览立即更新；只导入衣服时也能直接预览衣服本体。
- **所见即所得**：正面 / 侧面 / 背面切换，「游戏合成」「人物着装预览」与「单层 512 纹理」三种视图，可选「仅显示选中层」「参考线」「选中层 512 边界」；参考线包含发顶 / 头顶 / 下巴 / 腿部的水平基线与头中线 / 发中线的竖直基线，方便核对比例与贴合；右侧 512×512 实时预览就是会导出的贴图内容。支持带透明边的贴图，画布用深色棋盘格显示。
- **多种导出**：导出调整 JSON；导出当前层 PNG；导出全部修改 PNG；**导出修改包 ZIP**（修改后的 PNG + 调整 JSON + 中英说明，所有现代浏览器可用）。
- **直接写回（Chromium）**：Chrome / Edge / Opera / Brave 点「直接保存到贴图文件夹…」，写入前自动创建 `backup_YYYYMMDD_HHMMSS[_n]` 备份，写完后把新贴图作为基准，不会重复叠加。Firefox / Safari 点击同一按钮会自动改为下载 ZIP。
- **离线写回脚本**：`tools/apply_adjustments.py`（Python 3.8+ / Pillow，Windows / macOS / Linux）读取调整 JSON，支持非破坏性候选输出 `--out` 与原地覆盖 `--write`（自动备份、原子写入、校验画布尺寸、输出 `apply_report.json`）。
- **可验证**：仓库自带 Python 单元测试与浏览器端全功能测试；GitHub Actions 在 Windows / macOS / Linux 三个平台自动跑测试。

## 快速开始

### 方式 A：直接用浏览器（推荐）

1. 下载本仓库（`Code → Download ZIP` 并解压，或 `git clone` 你的仓库地址）。
2. 双击打开 **`index.html`**。无需安装、无需联网。
3. 点右上角「**加载文件夹**」，选择贴图所在目录。内置 OT 预设的推荐目录：
   `Mods/OverlimitTechnology/Textures/Things/OT/Characters/OT_OverlimitResearcher`
4. 在画布上调好位置后：
   - 所有浏览器：点「**导出修改包 ZIP**」，解压后把 `textures/` 里的 PNG 覆盖回贴图目录；或
   - Chrome / Edge：点「**直接保存到贴图文件夹…**」，选择贴图目录即可写回（自动备份）；或
   - 点「**导出 JSON**」，用下面的离线脚本或另一台电脑上的编辑器复现。

> 角色目录只放 9 张 Body / Head / Hair 贴图（也可手动多选）；或点「导入 JSON」恢复上次调整参数。调整外套时先加载角色目录，再点「**导入衣服**」选择独立衣物目录 `Mods/OverlimitTechnology/Textures/Things/OT/Apparel/OT_LabCoat` 里的 `OT_LabCoat_south.png / _east.png / _north.png`，导入后和头发、头面部一样整图拖动、等比缩放；右侧「人物着装预览」卡片会立刻显示外套穿在角色身上的效果，需要大图时点顶部「人物着装预览」页签（可勾 / 取消「显示衣服（Outfit）」对比）。导出时保持 `OT_LabCoat_*.png` 原文件名，可直接写回该衣物目录。

### 方式 B：发布到 GitHub Pages

仓库不需要任何构建步骤，`index.html` 就是站点入口：

1. 把仓库推送到 GitHub。
2. 打开仓库的 **Settings → Pages → Build and deployment**，Source 选 **Deploy from a branch**，Branch 选 `main`（或 `master`）和 **`/ (root)`**，保存。
3. 等 1–2 分钟，访问 `https://<你的用户名>.github.io/<仓库名>/`。
4. 之后任何电脑、甚至平板浏览器打开这个网址就能使用；不需要安装任何东西。

> GitHub Pages 是 HTTPS 安全上下文，Chromium 下仍可使用「直接保存到贴图文件夹」；Firefox / Safari 仍走 ZIP 下载。

## 界面与操作

| 操作 | 效果 |
| --- | --- |
| 右上角 `Language: ZH / EN` | 一键切换中文 / 英文界面；默认中文，选择自动记住 |
| 「加载文件夹」 | 选择整个贴图目录，自动按 `图层_视角` 识别文件，忽略备份 / 隐藏垃圾文件；同名图层取路径最浅的一份 |
| 「加载贴图」 | 手动多选若干张图，按住 Ctrl/⌘ 追加 |
| 「导入衣服」 | 把衣服贴图导入「衣服 Outfit」图层：文件名可任意，含 `正面/侧面/背面` 或 `south/east/north` 自动分视角，单张默认当前视角；非 512×512 图片按原比例居中放入 512 画布；只替换衣服层，不影响其它图层；导入后同样整图拖动 / 等比缩放 |
| 顶部「人物着装预览」 | 只读大图预览：按游戏内顺序（躯干 → 衣服 → 头部 → 头发）自动聚焦人物合成当前视角；不显示参考线 / 选中框 / 缩放把手，画布不可拖动，右侧移动缩放控件与方向键编辑暂时禁用；点「游戏合成」返回编辑 |
| 右侧「人物着装预览」卡片 | 随时显示当前视角的着装合成预览；调整位置 / 缩放 / 切视角 / 切换语言都会实时刷新，卡片下方提示当前合成状态；只导入衣服时显示衣服本体并提示先加载角色贴图 |
| 「显示衣服（Outfit）」 | 在预览中临时隐藏 / 显示衣服层（只影响预览，不改贴图、JSON 与导出；取景框保持不动，方便对比穿 / 不穿） |
| 「导入 JSON」 | 读取之前导出的调整 JSON；兼容早期单预设版本导出的旧格式 |
| 画布上拖动图层 | 整张图片整体平移（按逻辑像素吸附） |
| 拖右下角橙色小方块 | 整张图片绕中心等比缩放 |
| 「整图等比缩放」滑杆 | 50%–150%，步进 0.1% |
| 「整图中心 X / Y」 | 整张图片中心相对原始位置的偏移，单位逻辑 px（默认 1 逻辑 px = 4 原始 px） |
| 「选中层透明度」滑杆 | 在「游戏合成」中选中任意已加载图层时显示；0–100% 调整该层透明度（每个视角独立），合成、着装预览、单层预览与导出同步生效；100% 为原样 |
| 「角色存档 → 存储当前」 | 把当前角色目录名、角色贴图（Body / Head / Hair，不含 Outfit）、各层位置 / 缩放 / 透明度调整与当前视角 / 选中层保存为软件内部存档（仅本机当前浏览器 IndexedDB）；输入框留空时默认用角色目录名 |
| 存档条目「读取 / 重命名 / 删除」 | 读取恢复角色贴图与保存时的调整状态（衣服不导入）；重命名只改软件内显示名称，不改真实文件夹；删除只删软件内存档，不改动真实文件夹或贴图 |
| 「默认读取上一次编辑的角色（衣服不导入）」 | 勾选后编辑会自动保存，下次打开直接恢复到上次修改后的角色（位置 / 大小 / 透明度 / 视角，Body / Head / Hair），衣服不导入；关闭则空白启动 |
| 「仅显示选中层」 | 隐藏其它图层，只留当前选中层 |
| 「参考线」 | 显示/隐藏发顶、头顶、下巴、腿部的水平基线与头中线、发中线的竖直基线 |
| 「选中层 512 边界」 | 显示当前层整张方形贴图的可视边界 |
| 方向键 / Shift + 方向键 | 每次移动 0.25 / 1 逻辑 px |
| Ctrl/⌘ + Z、Ctrl/⌘ + Shift + Z | 撤销 / 重做（也有按钮） |
| 「导出当前层 PNG」 | 导出当前选中层调整后的 512×512 PNG |
| 「导出全部修改 PNG」 | 逐张下载所有被修改过的图层 |
| 「导出修改包 ZIP」 | 一次打包修改过的 PNG、JSON、README，可整体解压覆盖 |
| 「直接保存到贴图文件夹…」 | Chromium：备份后原地写入；其它浏览器：自动改为下载 ZIP |
| 「项目预设 → 导入 / 导出 / 恢复」 | 切换自定义项目预设，或找回内置 OT 预设 |
| 「全部重置」 | 清空已加载贴图和所有调整（有确认） |

「导出 JSON」会记录当前预设、每个图层的 `size / tx / ty`、`opacity`（0–1）、缩放比例和中心偏移，可在任何电脑上用同一编辑器「导入 JSON」恢复，也可以交给 `tools/apply_adjustments.py` 写回。

## 三种写回贴图的方式

### 1. 直接保存到贴图文件夹（Chromium 桌面浏览器）

点「**直接保存到贴图文件夹…**」并授权贴图目录：

- 写入前自动创建 `backup_YYYYMMDD_HHMMSS[_n]/`，保存被覆盖的原图；
- 只写入被修改过的图层，使用原文件名（扩展名统一为 `.png`）；
- 写入成功后撤销历史清空，基准重置为刚写入的贴图，后续再次保存不会重复叠加。

> 这种方式依赖 File System Access API。Firefox、Safari 或部分禁用该 API 的浏览器，点击后会提示并自动下载 ZIP。

### 2. 导出修改包 ZIP（所有浏览器）

点「**导出修改包 ZIP**」得到 `texture_adjust_bundle_YYYYMMDD_HHMMSS.zip`：

```text
texture_adjust_bundle_YYYYMMDD_HHMMSS.zip
├── README.txt                 # 中英使用说明
├── texture_adjust_YYYYMMDD_HHMMSS.json
└── textures/
    └── <被修改的图层，保持原文件名>.png
```

解压后把 `textures/` 里的 PNG 覆盖到 mod 的贴图目录即可。建议覆盖前自行保留一份原图备份。

### 3. 离线脚本写回（跨平台，结果稳定）

需要 Python 3.8+ 与 Pillow：

```bash
python -m pip install -r requirements.txt
```

**先输出到候选目录（不改原文件，推荐先看效果）：**

```bash
python tools/apply_adjustments.py texture_adjust_YYYYMMDD_HHMMSS.json --textures ./贴图目录 --out ./applied_textures
```

**确认无误后原地写回（自动备份原文件）：**

```bash
python tools/apply_adjustments.py texture_adjust_YYYYMMDD_HHMMSS.json --textures ./贴图目录 --write
```

Windows 上若 `python` 不可用，可改用 `py`；macOS / Linux 上一般用 `python3`。脚本不含任何绝对路径，贴图目录可以是任意位置（支持中文路径与带空格的路径）。

脚本行为：

- 按 JSON 的 `canvas` 校验源图尺寸，不一致会明确报错退出；若条目带有 `"normalizeToCanvas": true`（由「导入衣服」导入的非 `canvas × canvas` 衣服图产生），则先把整张源图按原比例 contain 居中放入透明 `canvas × canvas` 画布，再执行整图缩放 / 平移；
- 按 `loadedName` → `file` 顺序在 `--textures` 目录中找源文件；
- 使用**预乘 alpha 的 LANCZOS** 整图缩放（`RGBA → RGBa → resize → RGBA`），再把整图贴到透明画布的整数 `(tx, ty)`，超出画布部分自然裁掉；若条目带 `opacity`（0–1），再按比例缩放结果图层的 alpha（低于 1 时才生效）；
- 只处理 `changed: true` 且不是 `size=canvas, tx=0, ty=0, opacity=1` 的图层；仅改透明度（位置 / 缩放未变）的图层也会写回；
- `--write` 先把所有受影响文件（含目标同名文件）复制进唯一 `backup_YYYYMMDD_HHMMSS[_n]/`，再写临时文件并 `os.replace` 原子替换，最后在备份目录生成 `apply_report.json`；
- `--out` 不能等于 `--textures`；`--backup-dir` 也不能等于 `--textures`；拒绝多个条目映射到同一源 / 同一输出文件名。

更多参数、报告字段与故障排查见 [`docs/USAGE.md`](docs/USAGE.md)。

## 浏览器兼容

| 浏览器（桌面） | 加载文件夹 / 多选 | 编辑 / JSON / PNG | 修改包 ZIP | 直接保存到贴图文件夹 |
| --- | --- | --- | --- | --- |
| Chrome / Edge / Opera / Brave（近两年版本） | ✅ | ✅ | ✅ | ✅（File System Access API） |
| Firefox（近两年版本） | ✅ | ✅ | ✅ | ➖ 自动回退下载 ZIP |
| Safari 14+（macOS） | ✅ | ✅ | ✅ | ➖ 自动回退下载 ZIP |

- 页面针对桌面操作设计，窄屏 / 手机浏览器可以打开查看，但不建议作为主要编辑环境。
- 角色存档（IndexedDB）与启动自动读取需要浏览器允许本地 IndexedDB（Chrome / Edge / Firefox / Safari 近两年版本均支持，`file://` 直接打开也可用）；存档只存在本机当前浏览器里，清理浏览器站点数据会连同存档和自动读取设置一起移除。
- 直接双击 `index.html`（`file://`）即可使用全部核心功能；个别浏览器若限制本地文件下载或目录授权，可改用 GitHub Pages 或在本目录运行 `python -m http.server 8000` 后访问 `http://localhost:8000/`。

## 文件命名规则与识别

默认预设按以下规则从文件名识别「图层 + 视角」（忽略大小写，扩展名 `.png / .webp / .jpg / .jpeg`）：

```text
(?:^|[^A-Za-z0-9])(<图层 id>)[_-](<视角 id>)\.(png|webp|jpe?g)$
```

即图层 id 前面必须是开头或非字母数字字符（如 `_`、`-`、空格）：

- ✅ `OT_OverlimitResearcher_Hair_south.png` → 图层 `Hair`，视角 `south`
- ✅ `OT_OverlimitResearcher_Outfit_south.png` → 图层 `Outfit`，视角 `south`
- ✅ `Hair_south.png`、`hero-Hair-east.webp`
- ❌ `SomethingHair_south.png`（`Hair` 前是字母 `g`，不识别）

**衣服图层（Outfit）的宽松导入**：点「**导入衣服**」时文件名可以任意——只要名称中包含 `正面 / 侧面 / 背面`（或 `south / east / north`、`front / side / back`），就会自动分到对应视角；只有一张且名称不含视角时放入当前视角；多张都无法分辨视角时会提示你补上视角名后重试。衣服图不是 512×512（甚至不是正方形）时，会整张等比缩放（contain）居中放入 512 画布，不变形、不裁切；导出 JSON 会记录 `"normalizeToCanvas": true` 与原始尺寸 `sourceSize`，`apply_adjustments.py` 会按同样方式先归一化再写回。该操作只替换 `Outfit` 图层，不会清掉已加载的躯干 / 头面部 / 头发与它们的位置调整。若自定义预设里没有衣服图层，可把某个图层 id 设为 `Outfit`（或 `Clothes` 等），或在 `roles.outfit` 指定它。

加载文件夹时的处理：

- 跳过路径中包含 `backup_*`、`.git`、`__MACOSX`、`node_modules` 的文件，以及以 `._` 开头的 AppleDouble 文件；
- 同一个 `图层 + 视角` 出现多次时，保留路径层级最浅的一份，其余计入「忽略重复」；
- 无法识别的文件不会加载，并在提示条里告诉你忽略了多少个；
- 输出文件名 = 加载时的文件名去掉原图片扩展名 + `.png`（例如加载 `OT_OverlimitResearcher_Hair_south.png`，输出仍是这个名字；加载 `.jpg` 则输出同名 `.png`）。

## 自定义预设

预设决定画布尺寸、视角、图层、合成偏移和文件识别规则。仓库自带示例 [`presets/ot-overlimit-researcher.json`](presets/ot-overlimit-researcher.json)。最简单的做法：

1. 在编辑器右侧「项目预设」点「**导出当前预设**」，得到 `preset_<id>.json`；
2. 修改其中的 `id / name / title / titleEn / subtitle / subtitleEn / canvas / views / layers / offsets / roles` 等字段（视角与图层可选加 `labelEn`，不填时英文界面回退中文标签）；
3. 在编辑器点「**导入预设 JSON**」选择修改后的文件，页面会重新加载为新预设；
4. 想长期保存在仓库里，把文件放进 `presets/` 即可（可顺便提交 PR）。

最小示例（128×128 单角色两图层）：

```json
{
  "schemaVersion": 1,
  "id": "my-character",
  "name": "MyCharacter",
  "title": "RimTAE · 角色贴图对齐编辑器",
  "titleEn": "RimTAE · Character Texture Align Editor",
  "subtitle": "自定义预设",
  "subtitleEn": "Custom preset",
  "canvas": 128,
  "logicalScale": 2,
  "viewport": { "size": 640, "x": -60, "y": -25 },
  "views": [{ "id": "front", "label": "正面", "labelEn": "Front" }],
  "layers": [
    { "id": "Hero", "label": "角色", "labelEn": "Hero" },
    { "id": "Cape", "label": "披风", "labelEn": "Cape" }
  ],
  "offsets": { "front": { "Hero": [0, 0], "Cape": [0, 0] } },
  "roles": { "body": "Hero", "head": null, "hair": "Cape" },
  "recommendedFolder": "textures/my-character"
}
```

字段约束、角色字段含义和完整流程见 [`docs/USAGE.md`](docs/USAGE.md#自定义预设详解)。

## 仓库结构

```text
RimTAE/
├── index.html                          # 单文件编辑器（v1.5.1，离线可用，中英双语）
├── presets/
│   └── ot-overlimit-researcher.json    # 内置 OT_OverlimitResearcher 预设文件（含双语标签）
├── tools/
│   ├── apply_adjustments.py            # 跨平台写回脚本（Python 3.8+ / Pillow）
│   └── test_apply_adjustments.py       # 单元测试（自带合成贴图，不依赖 mod 资源）
├── examples/
│   └── texture_adjust_20261221_132007.json  # 真实调整 JSON 示例（RimWorld 超限研究机）
├── docs/
│   ├── USAGE.md                        # 详细使用手册：语言 / JSON / 预设 / CLI / 排错
│   ├── screenshot.png                  # 中文界面截图（右上角 Language: ZH / EN）
│   └── screenshot_en.png               # 英文界面截图
├── .github/workflows/tests.yml         # Windows / macOS / Linux 自动测试
├── requirements.txt                    # Pillow
├── CHANGELOG.md
├── LICENSE                             # MIT
└── README.md
```

## 本地测试

```bash
# Python 写回脚本单元测试（只用 Pillow，不依赖任何游戏或 mod 文件）
python -m unittest discover -s tools -v
```

`tools/test_apply_adjustments.py` 会在临时目录里生成合成透明贴图，验证整图等比缩放 + 平移、负偏移裁切、候选模式、原地写入与备份、旧版 JSON 兼容、JPEG 源输出 PNG、画布尺寸校验、空操作跳过、冲突参数拒绝、Outfit 图层写回、非画布尺寸衣服图归一化、服饰透明度（仅改透明度触发写回、0% 全透明、透明度结合缩放平移、非法透明度拒绝等）等 18 项行为。

编辑器本身为纯前端单文件：在 Chrome 中打开 `index.html` 后，用真实贴图走一遍「加载文件夹 → 拖动 / 缩放 / 输入偏移 → 切换着装预览 / 显示衣服开关 → 导出 JSON / ZIP → 导入 JSON → 恢复内置预设」即可验证；右上角切到 EN 可检查全界面英文、着装预览卡片与提示文案并切回中文。仓库 CI 也会检查 Python 语法、所有 JSON 可解析，以及 `index.html` 不含外部 http(s) 资源或本机绝对路径。

## 已知限制与隐私

- **只做整图变换与整体透明度**：缩放是整张 `canvas × canvas` 图片等比缩放，平移是整张图片平移，透明度作用于整张选中图层的 alpha（任意图层均可调）；不支持局部移动、逐行拉伸、补画，也不会改变画布尺寸。超出画布的部分会被裁掉。
- **缩放范围**：编辑器滑杆为 `50%–150%`（`MIN_SIZE` 为画布 50%，`MAX_SIZE` 为画布 150%）；离线脚本接受 `1..4×canvas` 的整数值，方便手工编辑 JSON 或后续扩展。
- **渲染差异**：浏览器 Canvas 与 Pillow 的 LANCZOS 实现可能在边缘 alpha 上产生约 1 像素阈值差异；同一输入下 `apply_adjustments.py` 与早期单预设写回脚本的输出逐字节一致。需要严格一致时统一用同一条路径（推荐离线脚本）。
- **基准重置**：直接写回后会以写入后的贴图为新基准；如果已经保存过又继续调整，会再次备份并覆盖。要完全回到最初版本，从 `backup_*` 目录拷回即可。
- **自定义预设保存在当前页面内存里**：刷新页面会回到内置 OT 预设；请用「导出当前预设」保存 JSON。
- **角色存档只在本机浏览器内部**：浏览器安全模型不会把所选文件夹的完整绝对路径交给页面；RimTAE 只记录角色目录名，并在当前浏览器的 IndexedDB 里保存角色贴图（Body / Head / Hair，不含 Outfit）的内部副本、每层的位置 / 缩放 / 透明度调整与角色视角，用于「读取」和启动自动读取。存档不跨浏览器 / 电脑同步，清理浏览器站点数据会移除存档与自动读取开关；重命名 / 删除只作用于软件内存档，不会修改或删除真实文件夹与贴图。
- **不修改游戏或 mod 文件结构**：只替换贴图 PNG；不读存档、不改 DLL、不联网。
- **隐私**：无统计、无遥测、无网络请求；贴图、JSON、ZIP 全部在本机生成与保存。

## English

**RimTAE (RimworldTextureAlignEditor)** is a portable, zero-install, offline web tool for aligning layered character textures (e.g. Body / Outfit / Head / Hair, each a whole 512×512 image). It performs **whole-image uniform scaling and translation only**, plus optional per-layer opacity for **any selected layer**, and can save character folders plus an internal copy of their character textures in this browser for one-click loading (outfit excluded) — no local warping, stretching or painting.

![RimTAE editor with English interface](docs/screenshot_en.png)

- **Run it**: double-click `index.html` (works from `file://`), or publish the repository on GitHub Pages (Settings → Pages → Deploy from branch → `main` / root). No build, no server, no CDN, no fonts fetched.
- **Bilingual UI**: use the `Language: ZH / EN` switch at the top-right of the header to switch the entire interface between Chinese and English (buttons, panels, view / layer tabs, canvas guide labels, status line, toasts and confirm dialogs). Chinese is the default; the choice is stored in `localStorage` on that computer.
- **Use it**: load a texture folder (nested `backup_*`, `.git`, `__MACOSX` and AppleDouble files are ignored) or select files manually; drag a layer to move the whole image, drag the corner handle / slider to scale it uniformly, type center offsets in logical pixels, nudge with arrow keys, undo / redo. Switch front / side / back views and compare compose view, read-only worn preview and single raw texture. Export an adjustment JSON (re-importable on any machine), PNG(s), or a **bundle ZIP** (changed PNGs + JSON + README) in any modern browser.
- **Outfit layer & “Import outfit”**: the built-in preset includes a 4th `Outfit` layer (9 character textures Body / Head / Hair + optional 3 outfit textures) drawn between Body and Head. Since R128 the lab coat is separate apparel in `Textures/Things/OT/Apparel/OT_LabCoat` (`OT_LabCoat_{south,east,north}.png`); load the character folder first, then use “Import outfit” to load the coat (export keeps the `OT_LabCoat_*.png` names so it writes straight back to that folder). The **Import outfit** button loads clothing textures with practically any file name: `正面 / 侧面 / 背面` (or `south / east / north`, `front / side / back`) in the name selects the view; a single file goes to the current view. Non-512×512 clothing images are scaled proportionally (contain) and centered on the 512 canvas without distortion or cropping (recorded as `"normalizeToCanvas": true` + `sourceSize` in the JSON; the CLI applies the same normalization). Importing replaces only the Outfit layer and keeps other layers and their adjustments untouched; the imported outfit can then be moved / scaled as a whole image like any other layer.
- **Selected layer opacity (any layer)**: select any loaded layer in Compose view to adjust its **opacity** from 0–100% (1% steps, independent per view, undo / redo / reset supported). The compose canvas, worn preview, single-layer preview, exported PNG / ZIP and `apply_adjustments.py` all apply the same alpha (100% is the original opaque look). It is stored as `opacity` (0–1) in the adjustment JSON; missing in older JSON means 1.
- **Character saves & last character (inside this browser only)**: the “Character saves (folder path)” card saves the character folder name, an internal copy of the character textures (Body / Head / Hair, never Outfit), **every layer's position / scale / opacity adjustments** and the current character view / selected layer in this browser's IndexedDB. “Save current” creates a save (custom name, defaults to the folder name). Each save can be **Load**ed (restores the 9 character textures and their saved adjustments; outfit is not imported), **Rename**d (in-app display name only; the real folder is untouched) or **Delete**d (removes only the RimTAE internal save; real folders and files are untouched). Enable **“Auto-load last edited character on startup (no outfit)”** to auto-save edits and reopen the last edited state (position / scale / opacity / view) next time; disable it to start blank.
- **Worn preview**: switch the top tab to **“Worn preview”** for a clean read-only large composite, or watch the always-visible **“Character worn preview”** card on the right while editing. It composites `Body → Outfit → Head → Hair` in in-game order for the current view with the current position / scale / opacity of each layer, auto-fits the character and re-renders live as you move / scale / change opacity layers or switch views. The **“Show outfit layer”** checkbox temporarily hides / shows the outfit for comparison without changing the textures, JSON or exports (framing stays fixed). Importing only the outfit still previews the clothing itself and reminds you to load the character folder.
- **Write back**:
  - Chromium desktop: **Save directly to texture folder…** backs up originals into `backup_YYYYMMDD_HHMMSS[_n]/` and overwrites changed PNGs atomically; other browsers automatically fall back to downloading the bundle ZIP.
  - Any OS: **`tools/apply_adjustments.py`** (Python 3.8+, Pillow):
    ```bash
    python -m pip install -r requirements.txt
    python tools/apply_adjustments.py adjust.json --textures ./textures --out ./candidates   # non-destructive
    python tools/apply_adjustments.py adjust.json --textures ./textures --write             # backup + overwrite
    ```
    Uses premultiplied-alpha LANCZOS on the whole image, applies optional layer `opacity` after the transform, validates canvas size, writes an `apply_report.json`, and keeps the output byte-identical to the original single-project script when opacity is 1.
- **Presets**: the built-in `OT_OverlimitResearcher` preset is included in `presets/ot-overlimit-researcher.json`; build custom presets (canvas, views, layers, compose offsets, filename matching, plus optional English fields `titleEn / subtitleEn / labelEn`) by exporting the current preset, editing the JSON and importing it back. Missing English fields fall back to the Chinese text. Full details are in [`docs/USAGE.md`](docs/USAGE.md).
- **Tests**: `python -m unittest discover -s tools -v` (18 tests, synthetic textures, Pillow only). GitHub Actions runs them on Ubuntu, Windows and macOS.
- **Character saves stay in this browser**: browsers never expose the full absolute path of a chosen folder to the page; RimTAE only records the folder name and keeps an internal copy of the character textures (Body / Head / Hair, never Outfit), layer adjustments and the character view in IndexedDB for Load and startup auto-load. Saves do not sync across browsers / computers, and clearing site data removes saves and the auto-load setting. Rename / Delete only affect the in-app save and never touch real folders or files.
- **License**: MIT.

## License

[MIT](LICENSE) © 2026 Albinoctilux