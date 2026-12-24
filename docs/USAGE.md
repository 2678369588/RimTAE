# 使用手册 · RimTAE（RimworldTextureAlignEditor）

本文档覆盖：界面语言、典型工作流、调整 JSON 字段、预设格式与自定义预设详解、离线脚本命令与报告、排错与回滚。首次使用先看根目录 [`README.md`](../README.md)。

## 目录

- [1. 典型工作流](#1-典型工作流)
- [1.2 人物着装预览（只读）](#12-人物着装预览只读)
- [1.3 任意图层透明度与角色存档](#13-任意图层透明度与角色存档)
- [1.5 界面语言（ZH / EN）](#15-界面语言zh--en)
- [2. 调整 JSON 格式](#2-调整-json-格式)
- [3. 自定义预设详解](#自定义预设详解)
- [4. 离线写回脚本参考](#4-离线写回脚本参考)
- [5. 排错与回滚](#5-排错与回滚)
- [6. 跨平台说明](#6-跨平台说明)

## 1. 典型工作流

以 RimWorld 角色 `OT_OverlimitResearcher` 为例（角色目录 `Mods/OverlimitTechnology/Textures/Things/OT/Characters/OT_OverlimitResearcher` 有 9 张 512×512 贴图：`Body / Head / Hair × south / east / north`；自 R128 起实验服改为独立外套装备，衣物贴图在 `Mods/OverlimitTechnology/Textures/Things/OT/Apparel/OT_LabCoat`，3 张 `OT_LabCoat_{south,east,north}.png` 可通过「导入衣服」载入 `Outfit` 层）：

1. 打开 `index.html`，点「加载文件夹」选择角色目录加载 9 张角色贴图（或点「加载贴图」手动多选）；需要连同外套一起预览时，再点「导入衣服」选择 `OT_LabCoat` 目录的 3 张外套贴图。右侧「人物着装预览」卡片会立即显示当前视角的穿着效果。
2. 顶部切到「正面」，底部切到「头发」或「衣服」；点「仅显示选中层」可以单独看这一层是否放对。
3. 调整只看整张图的变化：
   - 在画布上按住图层拖动 → 整张 512 图平移；
   - 拖右下角橙色小方块，或拖「整图等比缩放」滑杆 → 整张 512 图绕中心等比缩放；
   - 微调可在右侧输入「整图中心 X / Y」（单位逻辑 px，1 逻辑 px = 4 原始 px），或用方向键（0.25 逻辑 px/次，Shift 为 1 逻辑 px/次）。
4. 切「侧面」「背面」重复调整。右侧「人物着装预览」卡片实时显示当前视角的穿着效果；需要看大图时点顶部「人物着装预览」页签（只读）。右侧「导出贴图 · 512×512 实时预览」与「单层 512 纹理」视图显示的就是将要导出的整张透明 PNG。
5. 满意后导出：
   - **所有浏览器**：点「导出修改包 ZIP」，解压覆盖 `textures/`；
   - **Chrome / Edge**：点「直接保存到贴图文件夹…」，选择贴图目录（自动备份原图）；
   - **任意系统（推荐脚本）**：点「导出 JSON」，把 JSON 和贴图目录放到同一台机器上运行 `tools/apply_adjustments.py`。
6. 需要下次继续调：保存好「导出 JSON」或「导出修改包 ZIP」里的 JSON；下次先加载贴图，再点「导入 JSON」即可恢复全部数值继续编辑。也可以点右侧「角色存档（角色目录）」的「存储当前」把角色目录与角色贴图存进本机浏览器，下次直接「读取」；勾选「默认读取上一次编辑的角色（衣服不导入）」后，再打开会直接恢复到上一次修改后的角色状态（位置 / 大小 / 透明度 / 视角，衣服不导入）。

> 如果只改了某一张图，只有被改动的图层会写入；`changed: false` 的图层即使导出在 JSON 里也会被脚本跳过。

### 1.1 导入 / 调整衣服（Outfit 图层）

- 衣服图层 `Outfit` 位于 `Body` 与 `Head` 之间（与游戏内层级一致：躯干 → 衣服 → 头面部 → 头发），合成偏移与 `Body` 相同（三视角均为 `[56, 120]`）。
- 衣服贴图在独立衣物目录（内置预设为 `Mods/OverlimitTechnology/Textures/Things/OT/Apparel/OT_LabCoat`）时，最稳妥的是点「**导入衣服**」选择 `OT_LabCoat_south.png / _east.png / _north.png`。叫 `Outfit_south.png`、`OT_OverlimitResearcher_Outfit_south.png` 或含 `coat / apparel / 实验服 / 外套` 等关键词的文件名也会被「加载文件夹 / 加载贴图」识别为衣服层；导出时沿用源文件名（如 `OT_LabCoat_south.png`），可直接写回衣物目录。
- 其它任意文件名的衣服图：点顶部「**导入衣服**」多选文件。
  - 文件名含 `正面 / 侧面 / 背面`（或 `south / east / north`、`front / side / back`）→ 自动分到对应视角；
  - 只选一张且文件名不含视角 → 放入当前视角；
  - 多张都无法分辨视角 → 不加载，并提示在文件名中补上视角名；
  - 不是 512×512（含非正方形）的图片 → 整张按原比例缩放（contain）居中放入 512×512 透明画布，不变形、不裁切；JSON 记录 `normalizeToCanvas: true` 与 `sourceSize`；
  - 只替换 `Outfit` 图层，**不会清空**已经加载并调整好的躯干 / 头面部 / 头发；替换已有位置调整的衣服层前会弹出确认；
  - 导入后自动选中 `Outfit` 图层与第一个导入视角，拖动 / 滑杆 / 方向键 / 中心偏移 / 撤销重做 / 导出 JSON·PNG·ZIP / 直接保存到文件夹全部可用，操作对象始终是整张图。
  - **选中层透明度**：在「游戏合成」里选中任意已加载图层后，右侧「选中层调整」会出现「**选中层透明度**」滑杆（0–100%，步进 1%）；按视角独立保存，支持撤销 / 重做与「重置本层」。合成画面、人物着装预览、单层预览、导出 PNG / ZIP 与离线脚本都使用同一透明度；100% 为原始不透明外观。透明度写入 JSON 的 `opacity`（0–1）。
  - 导入后右侧「人物着装预览」卡片立刻按「躯干 → 衣服 → 头部 → 头发」合成当前视角；如果还没加载角色贴图，则直接预览衣服本体并提示先加载角色目录的 Body / Head / Hair。

## 1.2 人物着装预览（只读）

RimTAE 1.3.0 起提供两种同步的着装预览，均按当前各层的位置 / 缩放 / 透明度实时合成，**只用于查看，不会修改贴图、JSON 或导出结果**：

1. **右侧「人物着装预览」卡片（常驻）**
   - 480×600（4:5）画布，自动取景聚焦已加载图层；在「游戏合成」里拖动、缩放、输入偏移、切视角、切换语言或导入 / 替换衣服后都会立即刷新。
   - 合成顺序沿用游戏内绘制层级：`Body`（躯干）→ `Outfit`（衣服）→ `Head`（头面部）→ `Hair`（头发），并沿用预设中每个图层的合成偏移 `offsets`（与「游戏合成」一致）。
   - 勾选框「**显示衣服（Outfit）**」：临时隐藏 / 显示衣服层，用于对比穿 / 不穿外套的效果；只影响预览画面，不改贴图、JSON 与导出；取景框按全部已加载图层（含衣服）计算，所以切换开关时人物不会跳大小。
   - 未加载衣服时勾选框置灰；只加载了衣服时仍可预览衣服本体，卡片提示会提醒先加载角色贴图。
2. **顶部「人物着装预览」页签（只读大图）**
   - 用主画布显示同一套合成结果并自动放大聚焦人物，不绘制参考线、选中层边界、橙色选中框与缩放手柄。
   - 只读：画布拖动无效，「仅显示选中层 / 参考线 / 选中层 512 边界」以及右侧缩放滑杆、中心 X/Y、重置本层、方向键编辑和「导出当前层 PNG」暂时禁用；视图页签、图层页签、导出 JSON / ZIP、全部重置仍可用。
   - 点顶部「游戏合成」即可回到可编辑视图，之前的位置 / 缩放保持不变。
3. **自动取景规则**：取当前视角全部已加载图层（含衣服，不受「显示衣服」开关影响）的合成 bbox 并集，四周留白 = `10% × max(宽, 高)`，限制在 18–72 原始 px；按输出画布比例（主画布 1:1、右侧卡片 4:5）扩展为取景框并居中；取景高度至少 `0.55 × canvas`，避免只加载很小图层时过度放大。
4. **英文界面**：页签为 `Worn preview`，卡片标题为 `Character worn preview`，勾选框为 `Show outfit layer`，状态栏带 `Worn preview (read-only)`，卡片提示同步翻译。

## 1.3 任意图层透明度与角色存档

### 选中层透明度（所有图层）

- 在「游戏合成」中，任何已加载图层（躯干 `Body` / 衣服 `Outfit` / 头面部 `Head` / 头发 `Hair` 或自定义预设的其它图层）被选中时，右侧「选中层调整」都会显示「**选中层透明度**」滑杆：0–100%，步进 1%，每个图层 × 视角独立。
- 透明度会写入 `state.xf` 的 `opacity`（0–1），与位置 / 缩放一样参与 `changed` 判定、撤销 / 重做、单层重置与全部重置。
- 合成画面、人物着装预览、单层预览、导出 PNG / ZIP 与 `tools/apply_adjustments.py` 都应用同一透明度；100% 为原样。

### 角色存档（本机浏览器内部）

- **存储当前**：读取角色文件夹（或读取已有存档）后，右侧「角色存档（角色目录）」卡片显示当前角色目录名与已加载角色贴图数量。点「**存储当前**」把它存成软件内部存档；名称默认取角色目录名，也可以先在输入框里改名再保存。已有同名存档时会确认是否覆盖。
- 软件内部存档包含：存档名称（仅软件内显示）、角色目录名（浏览器只提供所选文件夹的名字，拿不到完整绝对路径）、当前 9 张角色贴图（`Body / Head / Hair` × `south / east / north`）的内部副本、**每层的位置 / 缩放 / 透明度调整**，以及角色贴图的当前视角 / 选中层；**衣服 `Outfit` 不保存**。
- 所有存档只写进本机当前浏览器的 IndexedDB（数据库 `rimtae_character_saves_v1`），不会写入、改动或删除真实文件夹里的任何文件。
- 每条存档有三个按钮：
  - **读取**：把存档里的角色贴图恢复到编辑器（9 张），同时恢复保存时的每层位置 / 缩放 / 透明度与角色视角 / 选中层（即“修改后的状态”，不是未修改的原始贴图），自动恢复角色目录名与存档名；不导入衣服（即使当前编辑器里已经导入了衣服，读取存档后 Outfit 会被清空）。衣服仍可用「导入衣服」单独加载。
  - **重命名**：只改 RimTAE 内部存档的显示名称，不改角色目录名，也不改真实文件夹名称。
  - **删除**：只删除 RimTAE 内部存档记录；不会删除或修改真实文件夹与贴图，也不影响当前已经加载的贴图。
- **默认读取上一次编辑的角色（衣服不导入）**：勾选后，设置保存在 `localStorage`（键 `rimtae.autoLoadLast` = `1`）；编辑（拖动 / 缩放 / 改透明度 / 方向键 / 导入 JSON / 重置 / 撤销重做）会自动写入“上一次编辑的角色”记录（约 0.2 秒防抖）。下次打开 `index.html` 且当前是同一预设时，会自动读取上一次编辑的角色贴图（`Body / Head / Hair`，衣服不导入），并直接恢复上次修改后的**位置、大小、透明度、视角与选中层**，同时把存档名与目录名填回界面。取消勾选后，下次打开以空白开始（已有的内部存档仍在列表中，可手动读取）。
- 每次成功加载角色文件夹、读取存档、保存存档或修改图层，都会更新“上一次编辑的角色”记录（独立于存档列表；删除某条存档不会删除这份“上次角色”记录）。旧版 RimTAE 记录里没有调整数据时，升级后的第一次读取只能按原始贴图恢复；导入一次最新调整 JSON 或重新调整后，后续自动读取就会保留修改后的状态。
- 注意：浏览器安全限制下，页面无法凭目录路径自动重新读取本地目录，所以“读取”和“自动读取”用的是本机浏览器内部保存的贴图副本与调整数据；换浏览器、换电脑、清理站点数据或换 `index.html` 所在路径（`file://` 的来源）后，存档/自动读取记录可能不可见。需要迁移或长期保存贴图时，仍以真实文件夹和「导出 JSON / 修改包 ZIP」为准。

## 1.5 界面语言（ZH / EN）

打开 `index.html` 后，页面**右上角**有 `Language: ZH / EN` 切换按钮：

- 默认中文（ZH）；点击 **EN** 后，按钮、标题、模式页签、视角 / 图层页签、选中层调整、导出与预设面板、使用说明、画布参考线标签、状态栏、错误提示 / 确认框 / 通知等**整个界面**都会切换为英文；点 **ZH** 切回中文。
- 当前选择保存在浏览器的 `localStorage`（键 `rimtae.lang`，值为 `zh` / `en`），下次打开自动沿用；不联网、不上传。
- 内置 OT 预设自带双语标题、副标题、视角与图层标签。自定义预设可选填写 `titleEn / subtitleEn / labelEn`；不填时英文界面回退显示中文字段。
- 导出 JSON 时的 `tool` 字段为 `RimTAE (RimworldTextureAlignEditor)`，`appVersion` 为 `1.5.1`；这些只是说明性字段，旧版 JSON 仍可直接导入。

## 2. 调整 JSON 格式

编辑器导出的 JSON 示例（节选）：

```json
{
  "tool": "RimTAE (RimworldTextureAlignEditor)",
  "version": 1,
  "appVersion": "1.5.1",
  "presetId": "ot-overlimit-researcher",
  "presetName": "OT_OverlimitResearcher",
  "preset": { "id": "ot-overlimit-researcher", "name": "OT_OverlimitResearcher" },
  "canvas": 512,
  "logicalScale": 4,
  "unit": "raw px; 1 logical px = 4 raw px",
  "updatedAt": "2026-12-21T13:39:52.000Z",
  "views": {
    "south": {
      "Hair": {
        "file": "OT_OverlimitResearcher_Hair_south.png",
        "loadedName": "OT_OverlimitResearcher_Hair_south.png",
        "changed": true,
        "scale": 0.910156,
        "size": 466,
        "tx": 26,
        "ty": 13,
        "opacity": 1,
        "centerShiftRaw": [3, -10],
        "centerShiftLogical": [0.75, -2.5]
      },
      "Outfit": {
        "file": "OT_LabCoat_south.png",
        "loadedName": "OT_LabCoat_south.png",
        "changed": true,
        "scale": 1,
        "size": 512,
        "tx": 0,
        "ty": 0,
        "opacity": 0.6,
        "centerShiftRaw": [0, 0],
        "centerShiftLogical": [0, 0]
      },
      "Head": {
        "file": "OT_OverlimitResearcher_Head_south.png",
        "loadedName": "OT_OverlimitResearcher_Head_south.png",
        "changed": false,
        "scale": 1,
        "size": 512,
        "tx": 0,
        "ty": 0,
        "opacity": 1,
        "centerShiftRaw": [0, 0],
        "centerShiftLogical": [0, 0]
      }
    }
  }
}
```

真正参与写回计算的只有：

| 字段 | 位置 | 含义 |
| --- | --- | --- |
| `canvas` | 根节点 | 方形画布边长（原始 px），默认 512；脚本用它校验源图尺寸必须是 `canvas × canvas` |
| `views.<视角>.<图层>.changed` | 条目 | 必须为 `true` 才会处理；`false` 或缺省跳过 |
| `size` | 条目 | 整张源图等比缩放后的边长（原始 px 整数）；缺省视为 `canvas` |
| `tx` / `ty` | 条目 | 缩放后的整张图**左上角**在透明画布中的整数坐标（原始 px）；可为负；缺省为 0 |
| `opacity` | 条目（可选） | 整层透明度，0–1 的数字；缩放 / 平移后再把结果图层 alpha 乘以该值；`1` 或缺省视为原样；非法值（布尔、超出 0–1、非数字）会报错 |
| `loadedName` | 条目 | 加载时的源文件名（推荐保留）；脚本优先按它在 `--textures` 里找源文件 |
| `file` | 条目 | 导出 / 写回的目标文件名；脚本在 `loadedName` 找不到时按它找，输出统一为 `.png` |
| `normalizeToCanvas` | 条目（可选） | 为 `true` 时（由「导入衣服」读入非 `canvas × canvas` 衣服图产生），脚本先把整张源图按原比例 contain 居中放入透明 `canvas × canvas` 画布，再执行整图缩放 / 平移；缺省 `false`，仍要求源图本身是 `canvas × canvas` |
| `sourceSize` | 条目（可选） | 说明性字段：导入衣服图时的原始 `[宽, 高]`（原始 px） |

其余 `tool`、`version`、`appVersion`、`presetId`、`presetName`、`unit`、`updatedAt`、`scale`、`centerShiftRaw`、`centerShiftLogical` 均为说明性字段，方便人读与其它工具使用，写回时不需要它们。

### 变换模型（整张图，不做局部变形）

1. 若条目带 `"normalizeToCanvas": true` 且源图不是 `canvas × canvas`：先整张按原比例 contain 缩放并居中放入 `canvas × canvas` 透明画布（浏览器在导入时完成，脚本在写回前完成）；
2. 把 `canvas × canvas` 的源图**整张**用预乘 alpha 的 LANCZOS 缩放到 `size × size`；
3. 新建同样是 `canvas × canvas` 的全透明画布；
4. 把缩放后的整图按左上角 `(tx, ty)` 合成上去；超出画布的部分被裁掉，不扩展画布；
5. 若 `opacity < 1`，把结果图层每个像素的 alpha 乘以 `opacity`（`0` 即全透明）。只改透明度、位置 / 缩放未变的图层同样会被写回。

因此：

- 中心偏移（原始 px）= `(tx + size / 2 - canvas / 2, ty + size / 2 - canvas / 2)`；
- 中心偏移（逻辑 px）= 上面的值 ÷ `logicalScale`；
- 例：`canvas=512, size=466, tx=26, ty=13` → 中心偏移 = `(3, -10)` 原始 px = `(0.75, -2.5)` 逻辑 px。

### 兼容旧版 JSON

早期编辑器只导出 `{ tool, version, canvas, unit, updatedAt, note, views: {...} }`，没有 `presetId / appVersion / logicalScale`。新编辑器与 `apply_adjustments.py` 都兼容：

- 编辑器「导入 JSON」：`canvas` 必须与当前预设一致；`presetId` 缺失时直接按同名视角 / 图层匹配；存在且不同时会弹确认；
- 脚本：只要求根节点有 `canvas` 与 `views`，条目里只要有 `changed`、`file` / `loadedName`、`size`、`tx`、`ty` 即可；`opacity` 可缺省（视为 1）。

仓库里的 `examples/texture_adjust_20261221_132007.json` 就是这样一份旧格式的真实导出（只把正面 `Hair` 从 512 缩到 429 并平移 `(42, 56)`）。

## 自定义预设详解

预设是一个 JSON 文件，决定「画布尺寸、有哪些视角、有哪些图层、合成预览怎么摆、文件怎么命名识别」。编辑器内置的 `OT_OverlimitResearcher` 预设与 [`presets/ot-overlimit-researcher.json`](../presets/ot-overlimit-researcher.json) 完全一致。

### 字段表

| 字段 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `schemaVersion` | 否 | 导出时写 1 | 预设格式版本；导入时不强制 |
| `id` | 否 | `custom` | 预设标识，导出 JSON 的 `presetId` 会用它；避免空格 |
| `name` | 否 | 同 `id` | 预设显示名（如 `OT_OverlimitResearcher`） |
| `title` | 否 | `RimTAE · 角色贴图对齐编辑器` | 页面中文主标题 |
| `titleEn` | 否 | 回退到 `title` | 页面英文主标题（Language 切到 EN 时显示） |
| `subtitle` | 否 | 空 | 标题下方中文小字说明 |
| `subtitleEn` | 否 | 为空时回退 `subtitle` | 标题下方英文小字说明 |
| `canvas` | 否 | `512` | 源图与输出画布的边长，**64–2048 的整数**；一般贴图必须是这个尺寸的正方形；例外：「导入衣服」读入非此尺寸的衣服图时会整图等比 contain 居中放入该画布（JSON 带 `normalizeToCanvas: true`） |
| `logicalScale` | 否 | `4` | 1 逻辑 px 等于多少原始 px，`0 < 值 ≤ 64`；中心 X/Y 输入框与方向键按逻辑 px 计算，JSON 的 `size/tx/ty` 始终是原始 px |
| `viewport.size` | 否 | `640` | 合成预览窗口边长（像素），只影响显示 |
| `viewport.x` / `viewport.y` | 否 | `-60` / `-25` | 合成预览窗口左上角偏移（像素），只影响显示 |
| `views` | **是** | — | 非空数组，最多 12 项，每项 `{ "id": "south", "label": "正面", "labelEn": "Front" }`（`labelEn` 可选，缺省回退 `label`） |
| `layers` | **是** | — | 非空数组，最多 12 项，每项 `{ "id": "Hair", "label": "头发", "labelEn": "Hair" }`（绘制顺序：靠后的画在上层） |
| `offsets` | 建议 | 缺失按 `[0, 0]` | `offsets.<视角>.<图层> = [x, y]`，合成预览中该层整张图的显示偏移（像素，与原始 px ÷ `logicalScale` 相加）；只影响预览，不影响导出 |
| `roles` | 否 | 自动匹配 | `{ body, outfit, head, hair }`，值为图层 id 或 `null`；决定「导入衣服」写入哪个图层，以及默认选中层（优先 `hair`，其次 `head`，最后 `body`）与「参考线」用哪些图层画基准线；`outfit` 缺省时会尝试按图层 id 别名匹配 |
| `recommendedFolder` | 否 | 空 | 空态提示里显示的推荐贴图目录，纯文本 |

### 约束与命名

- `views[].id`、`layers[].id` 只能由 **1–24 位字母或数字** 组成（`A-Z a-z 0-9`），同一个数组内不区分大小写也不能重复；`label` 可写中文。
- 默认文件名识别正则（忽略大小写，`.png/.webp/.jpg/.jpeg`）：

  ```regex
  (?:^|[^A-Za-z0-9])(<图层 id 之一>)[_-](<视角 id 之一>)\.(png|webp|jpe?g)$
  ```

- 图层 / 视角 id 会按长度从长到短匹配，避免 `Hair` 被 `HairLong` 抢先；`roles` 找不到时会尝试别名：`body/torso`、`outfit/clothes/clothing/apparel/coat/dress/shirt`、`head/face`、`hair`。
- 名称前必须是开头或非字母数字字符，所以 `demo_Hero_front.png`、`Hero-front.png` 都能识别，`myHero_front.png` 不能识别。内置预设还支持通过「导入衣服」使用任意文件名的衣服图（见 §1.1）。

### 创建自定义预设的步骤

1. 打开 `index.html`，在「项目预设」点「**导出当前预设**」，得到 `preset_ot-overlimit-researcher.json`；
2. 复制一份并改名为例如 `preset_my-character.json`，修改 `id / name / title / titleEn / subtitle / subtitleEn / canvas / views / layers / offsets / roles / recommendedFolder`（视角与图层可加 `labelEn` 供英文界面显示）；
3. 编辑器里点「**导入预设 JSON**」选择该文件；页面标题、画布、视角页签、图层页签、空态提示会按新预设刷新；
4. 若当前已经加载了贴图且有未导出修改，导入前会先确认，避免误丢调整；
5. 确认可用后把文件放进仓库的 `presets/` 目录，方便分享与版本管理（可提交 PR）；
6. 想恢复内置 OT 预设，点「**恢复内置预设**」即可（会清空已加载贴图与当前调整，有确认）。

> 预设只保存在当前页面内存中，刷新页面会回到内置 OT 预设；请务必导出保存为文件。

### 内置预设的图层与贴图（9 张角色 + 3 张可选外套）

角色目录 9 张：`OT_OverlimitResearcher_<Body|Head|Hair>_<south|east|north>.png`；外套 3 张（独立衣物目录）：`OT_LabCoat_<south|east|north>.png`（由「导入衣服」载入 `Outfit` 层，导出文件名与源文件同名）：

| 图层 id | 标签 | 绘制顺序 | 说明 |
| --- | --- | --- | --- |
| `Body` | 躯干 | 最底 | 身体底图，合成偏移三视角均为 `[56, 120]` |
| `Outfit` | 衣服 | Body 之上、Head 之下 | 可选层；R128 起对应独立外套「超限实验服」`OT_LabCoat_{south,east,north}.png`（`Apparel/OT_LabCoat` 目录），合成偏移与 Body 相同；用「导入衣服」载入 / 替换 |
| `Head` | 头面部 | Outfit 之上 | east 偏移 `[104, -56]`，south / north `[56, -56]` |
| `Hair` | 头发 | 最顶 | 偏移同 Head |

| 视角 id | 标签 |
| --- | --- |
| `south` | 正面 |
| `east` | 侧面 |
| `north` | 背面 |

## 4. 离线写回脚本参考

```text
python tools/apply_adjustments.py <adjust.json> --textures <贴图目录> [--out <候选目录> | --write [--backup-dir <备份目录>]]
```

| 参数 | 说明 |
| --- | --- |
| `adjust.json` | 位置参数，编辑器导出的调整 JSON（支持 UTF-8 BOM） |
| `--textures DIR` | 必填，源贴图所在目录（PNG / WebP / JPEG 都可用作源，输出统一 PNG） |
| `--out DIR` | 非破坏性模式（默认）：只把修改过的图层和 `apply_report.json` 写到该目录，不动源目录；不传时默认写到当前工作目录下的 `./applied_textures`；**不能与 `--textures` 相同** |
| `--write` | 原地覆盖模式：先备份受影响文件，再写回 `--textures` 目录；与 `--out` 互斥 |
| `--backup-dir DIR` | 配合 `--write` 指定备份目录（不存在会自动创建）；不传时在 `--textures` 下新建唯一 `backup_YYYYMMDD_HHMMSS[_n]/`；**不能等于 `--textures`** |
| `--version` | 显示脚本版本 |

> 衣服图层若带 `"normalizeToCanvas": true`，脚本会自动把非 `canvas × canvas` 的源衣服图先整张等比 contain 居中放入透明 `canvas × canvas` 画布，再照常缩放 / 平移；带 `opacity` 时最后再缩放 alpha。结果里的 `normalizeToCanvas` 表明是否做了这一步。

常用命令：

```bash
# 先看候选结果（推荐）
python tools/apply_adjustments.py texture_adjust_20261221_134000.json --textures "./我的贴图" --out "./候选输出"

# 确认后原地写回，自动备份
python tools/apply_adjustments.py texture_adjust_20261221_134000.json --textures "./我的贴图" --write

# 指定备份位置
python tools/apply_adjustments.py texture_adjust_20261221_134000.json --textures "./我的贴图" --write --backup-dir "./贴图备份_20261221"
```

### `apply_report.json`

- 候选模式：写到 `--out` 目录；`mode` 为 `"candidate"`；
- 原地模式：写到备份目录；`mode` 为 `"write"`，每个结果额外有 `writtenInPlace: true` 与 `backup` 路径。

结构：

```json
{
  "tool": "RimTAE apply_adjustments.py",
  "version": "1.5.1",
  "appliedAt": "2026-12-21T13:45:00",
  "jsonPath": "/path/to/adjust.json",
  "texturesDir": "/path/to/textures",
  "mode": "candidate",
  "outputDir": "/path/to/candidates",
  "canvas": 512,
  "results": [
    {
      "view": "south",
      "layer": "Hair",
      "size": 466,
      "tx": 26,
      "ty": 13,
      "opacity": 1,
      "normalizeToCanvas": false,
      "source": "/path/to/textures/OT_OverlimitResearcher_Hair_south.png",
      "output": "/path/to/candidates/OT_OverlimitResearcher_Hair_south.png",
      "sourceSha256": "…",
      "outputSha256": "…",
      "writtenInPlace": false
    }
  ]
}
```

### 退出码与错误信息

- `0`：成功（包括「没有需要应用的已修改图层」）；
- `1`：业务错误，例如源文件缺失、源图尺寸不是 `canvas × canvas`、`--out` / `--backup-dir` 与 `--textures` 冲突、多个条目指向同一源或同一输出名、JSON 结构不合法；
- `2`：命令行参数错误或未安装 Pillow（`python -m pip install pillow`）。

常见错误：

| 错误信息 | 原因与处理 |
| --- | --- |
| `source texture not found in ...: tried ...` | JSON 里的 `loadedName` / `file` 在 `--textures` 里找不到；确认贴图目录选对、文件名一致，或在 JSON 里改成当前文件名（优先改 `loadedName`） |
| `source texture is 1024x1024, expected 512x512` | 源图不是当前预设的方形画布尺寸；检查 `canvas` 或换正确尺寸的源图。衣服图层通过「导入衣服」读入非 512 图时 JSON 会带 `normalizeToCanvas: true`，脚本会自动归一化；若手工删掉了这个字段就会报此错 |
| `--out must differ from --textures` | 候选模式必须输出到另一个目录；想覆盖就用 `--write` |
| `--backup-dir must differ from --textures` | 备份目录不能就是贴图目录本身；换一个子目录或其它目录 |
| `multiple entries resolve to the same output file name` | 同一个视角 / 图层重复，或不同源文件导出成同一个名字；检查 JSON 条目的 `file` |
| `JSON is missing the 'views' object` | 选错了 JSON 文件（例如选成了预设 JSON）；选调整 JSON |

## 5. 排错与回滚

**贴图没被识别 / 加载数量不对**

- 看提示条「已加载 x/y 张；忽略未识别 n 个」；确认文件名里 `图层id_视角id` 前是开头或非字母数字字符（如 `_`、`-`、空格），扩展名是 `.png/.webp/.jpg/.jpeg`。
- 一个目录里有多份同名图层时，只加载路径最浅的一份；`backup_*`、`.git`、`__MACOSX`、`._*` 会被静默忽略。
- 文件尺寸与预设 `canvas` 不一致时会被跳过，并在提示条显示跳过数量；只有衣服图层 `Outfit` 例外：可通过「导入衣服」读入任意尺寸图片并整图等比居中放入画布（不会变形或裁切）。
- 衣服贴图未出现：内置预设的角色目录只有 9 张 Body / Head / Hair；点「导入衣服」手动选择 `Mods/OverlimitTechnology/Textures/Things/OT/Apparel/OT_LabCoat` 里的 `OT_LabCoat_{south,east,north}.png`；多张衣服图无法分辨视角时，把文件名加上 `正面 / 侧面 / 背面`（或 `south / east / north`）再导入。

**「直接保存到贴图文件夹」不可用**

- 该按钮依赖 `showDirectoryPicker`（Chromium 桌面版支持；Firefox / Safari 不支持）。不支持时点击会自动改为下载 ZIP，按 ZIP 说明解压覆盖即可。
- 如果 Chrome 在 `file://` 下拦截目录授权（少数旧版本或企业策略），可以用 GitHub Pages 访问，或在该目录运行 `python -m http.server 8000` 后打开 `http://localhost:8000/`。

**保存过一次后再次保存，调整似乎叠加了？**

- 直接保存成功后，编辑器会以刚写入的贴图为新基准并把调整重置为 100% / (0,0)，因此再次保存不会重复叠加；但如果你在保存后继续调，再保存时会再次备份并继续修改当前文件。要回到最初版本，把最早的 `backup_*` 里的 PNG 拷回贴图目录即可。
- 离线脚本 `--write` 同理：每次运行都是对当前源文件应用本次 JSON；不要在未回滚的目录上重复运行同一份「增量」JSON 两次。

**浏览器导出和 Python 脚本输出有极小差别**

- 浏览器 Canvas `drawImage` 与 Pillow LANCZOS 在透明边缘的舍入可能相差约 1 个像素阈值；两者都只做整图等比缩放 + 平移。开发时已交叉验证：`apply_adjustments.py` 与早期的单预设写回脚本在相同输入下输出逐字节一致。需要严格一致时，全部走离线脚本或全部走浏览器直接保存。
- 推荐工作流：浏览器里调好 → 导出 JSON → 脚本 `--out` 出候选 → 确认后 `--write`。

**回滚**

- 直接保存 / 脚本 `--write` 都会自动生成 `backup_YYYYMMDD_HHMMSS[_n]/`：把其中被备份的 PNG 拷贝回贴图目录，再把该备份目录删掉即可。
- 候选模式 `--out` 不修改源文件，直接删除候选目录即可。

**性能**

- 「导出修改包 ZIP」为纯前端实现，所有修改层 PNG 会在浏览器内存里打包，几十张 512–2048 图没有问题；极端大画布 / 极多图层时若浏览器卡顿，可改用「导出当前层 PNG」逐个导出或直接用离线脚本。

## 6. 跨平台说明

| 场景 | Windows | macOS | Linux |
| --- | --- | --- | --- |
| 打开编辑器 | 双击 `index.html` | 双击 `index.html` | `xdg-open index.html` 或浏览器打开文件 |
| Python 命令 | `python` 或 `py -3` | `python3` | `python3` |
| 创建虚拟环境 | `python -m venv .venv` → `.venv\Scripts\activate` | `python3 -m venv .venv` → `source .venv/bin/activate` | 同 macOS |
| 安装依赖 | `python -m pip install -r requirements.txt` | `python3 -m pip install -r requirements.txt` | `python3 -m pip install -r requirements.txt` |
| 贴图目录示例 | `...\OT_OverlimitResearcher` | `.../OT_OverlimitResearcher` | `.../OT_OverlimitResearcher` |

- 脚本只使用 Python 标准库 + Pillow，内部全部用 `pathlib`；报告和错误里的路径是当前系统路径；支持中文、空格路径。
- 脚本保存 PNG 时用 `target.png.tmp_apply` 临时文件再 `os.replace` 原子替换，Windows / macOS / Linux 行为一致。
- 仓库 CI（`.github/workflows/tests.yml`）在 Ubuntu / Windows / macOS 上跑 `python -m unittest discover -s tools -v`，并检查 Python 语法、JSON 可解析性、以及 `index.html` 不包含外部 HTTP 资源或硬编码本机路径。