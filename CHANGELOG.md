# 更新日志

## v0.3.1（2026-12-16）

> 字体修复：标题、品牌与子标题呈现 Futura 风格的几何无衬线，正文与控件呈现 Helvetica 风格，
> 不再因为本机没装这两款商业字体而退回 Segoe UI 或 Arial。七个外观开关没有增删，取值全部不变。

### 修复

- 标题、品牌刊头、子标题与看板大数字改用内嵌的 **Jost Variable**（Futura 风格，开源）为主字体；
  其余拉丁正文、表格和控件改用内嵌的 **TeX Gyre Heros**（Helvetica 风格，开源）为主字体。
  中文字符继续由 Microsoft YaHei UI / Noto Sans SC 等系统 CJK 字体承接，代码保留原等宽字体栈。
- 移除主题变量里以 Century Gothic、Segoe UI、Avenir、Avant Garde 为主的旧字体栈，
  不再让正文首选与孤星排版无关的系统回退字体。
- `build_preamble()` 现在生成六个 `@font-face`：Jost 正体与斜体（可变字重 100–900），
  TeX Gyre Heros Regular / Bold / Italic / Bold Italic（400 / 700）。字体以 WOFF2 data URI
  嵌入注入样式，注入到 dashboard 的 `dist/index.html` 后无需外链 CDN 或插件目录相对路径，离线可用。
- `_font_face()` 对缺失的单个字体文件只跳过该字面，仍可回退到系统字体；`lt_stylegate` 原样保留
  `@font-face`，不把它错误加前缀。

### 字体资产与许可

- 新增 `theme/fonts/`：六个 WOFF2 字面、`Jost-OFL-LICENSE.txt`、`GUST-FONT-LICENSE.txt` 与
  `README.md`（来源、版本、转换方式、替代关系与 CJK 回退说明）。
- **Jost**：Fontsource `@fontsource-variable/jost@5.3.1` 的拉丁子集正体与斜体，上游 v20，
  Copyright 2020 The Jost Project Authors，SIL OFL 1.1，字形未修改。
- **TeX Gyre Heros 2.609**：GUST e-foundry 官方 OTF 包，用 fontTools 仅无损转封为 WOFF2，
  未改轮廓、未重命名字体内部名称，GUST Font License。随包附带两份许可原文。
- 主题 README 更新标题层级说明，补充「字体」一节与字体排错 FAQ。主 MIT 许可覆盖主题代码，
  字体依各自许可分发。

### 验证

| 检查项 | 结果 |
|---|---|
| 生成样式静态自检 | 六个 `@font-face` 全部存在，内嵌字节分别匹配六个源 WOFF2；字体变量与正文不再含旧回退家族 |
| 无头 Edge 159 预览（真实宿主 CSS + 主题注入结果） | 六个字面全部 `loaded`；`CSS.getPlatformFontsForNode` 实测品牌刊头与看板大数字为 Jost-Bold，拉丁正文为 TeXGyreHeros-Regular；中文为 Microsoft YaHei UI；代码仍为 Cascadia Mono |
| 生成与热重载 | 工作区生成的样式与运行实例注入的样式一致；实际运行实例重载后注入六个字面，排版目视正常 |
| 发布元数据 | manifest 校验通过，`version` 与 `config_version` 均为 `0.3.1`；仓库不含用户 `config.toml` |

### 兼容性

- 插件版本从 `0.3.0` 升到 `0.3.1`，默认 `config_version` 同步为 `0.3.1`；
  七个外观开关的名称、取值、默认值以及配置分组均未改变，原有 appearance 设置仍由同一配置模型解析。
- 宿主兼容性要求与注入标签不变，仍为 `maibot-lone-trail-theme`；未改官方 Dashboard 构建资产。

## 0.3.0

整体重做：题材从「NASA 朋克控制台」改成《孤星》本身的视觉语言 —— 之前那套炭灰舱壁 + 雷达轨道 +
三路电平读起来是通用航天件，没有一件是孤星独有的。

**配色**（`lt_variants.py`）

- 浅色改成活动主页那套「微微泛黄的聚酯白」（纸 `#ECE7DA` / 墨 `#1A1A18`），不再是近黑炭灰；
  深色改成 S 关那套「无尽黑夜里的极简白色符号」（纸 `#0A0A0B` / 墨 `#F4F1E8`）。
- 三档底色（void / slate / carbon）键名不变、语义重定：孤星本家 / 冷调 / 暖调，旧配置继续有效。
- 新增胶片偏色（PV 里那层「时代剪影」的绿）：只进渐变与光晕，不当文字色。
- 天幕、刻度、孤星、光晕全部跟着本模式的墨走（`--lt-dot` / `--lt-tick` / `--lt-star` /
  `--lt-star-halo` / `--lt-cast` / `--lt-cast-soft`），分片里仍然不写死任何色值。
- 阴影按模式分开：浅色是纸面上的一层暖灰，深色是黑里的一层黑。

**布景**（`20-film.css` / `40-sky.css`，替换 `20-crt.css` / `40-orbit.css`）

- 主区背景的同心轨道换成挂在 shell 伪元素上的两块布景（shell 不滚动，所以跟着视口固定）：
  顶上一道三色带 + 半调点阵（向下淡出）+ 胶片绿光晕；右缘一把高度计 —— 短刻度每 8px、
  长刻度每 40px，6972 星荚是三色横带、6152 已知极限是虚线，尺顶是孤星与一道竖向光芒。
- 胶片层：扫描线 + 柱镜光栅 + 暗角 + 颗粒，浓度整体压低（「淡」档只留淡扫描线与暗角）。
- 主区底色改 `background-color: transparent !important` —— 宿主在现代风格下把它挂在
  `:root[data-dashboard-style=modern]` 上，特异性高于门控前缀。

**侧栏面板**（`50-dock.css` / `lt-theme.js`）

- 舱室面板改成高度计面板：左一把尺（刻度 / 6972 星荚 / 6152 已知极限 / 指针 / 孤星），
  右读数与万星园环形图纸（01 → 04 的迭代 + 穹顶光眼），下面一行摩尔斯电码（拼的是 `LONE`）与任务钟。
- 指针从 6152 爬到 6972 并突破，抵达时星荚标记闪两下；读数是纯 CSS 的
  （`@property --lt-alt` 注册整数 + `counter()`），与指针共用一条 14 秒时间轴，不靠脚本定时器。
- 分级阈值重排：先摘摩尔斯（< 19rem）与环形图纸（< 16rem），再摘片头码（< 12rem）、
  高度计（< 8rem），最后整块消失（< 4.5rem）。

**主区层次**（`45-hierarchy.css`）

- 页标题加色度偏移：青往左、红往右下各错开一点，像磁带色度信号串扰造成的套印错位。
- 其余沿用并入本版：四级标题标记、表单分区自动编号与三色游标、卡片头带与接缝、
  看板模块换肤、表格头底带。
- 侧栏面板改挂到**工具区之前**（侧栏最底部），不再插在导航区之后 —— 聊天页的侧栏在导航区下面还有一整块
  会话列表，插在导航后面会把列表挤到面板底下。面板高度封顶 22rem，不再压扁列表。
- 修复浅色模式下侧栏底部按钮「消失」：宿主把整套 `--obs-*`（导航键 / 图标键的墨色与底色、输入底、铭牌）声明在
  `[data-observation-shell]` 上，值是 `hsl(var(--muted-foreground))` 这类引用；自定义属性在声明元素上就解析完了，
  继承进侧栏不会重新求值，于是浅色模式下侧栏里的图标键拿到的仍是浅色墨色（黑底上的深灰字）。
  现在在侧栏上按侧栏自己的深色 token 重新声明一遍，侧栏恒深时这些控件跟着走。

**配置**：`stripe` 开关的语义从「三色条与轨道」改成「三色条与高度计」，`crt` 从「CRT 层」改成「胶片层」；
键名与取值不变，旧配置无需迁移。`config_version` 与 manifest 版本同步到 0.3.0。

## 0.2.0

适配宿主升级（dashboard 1.7.0 → 1.10.10，SDK 2.23.0，MaiBot 核心仍为 1.4.10）。
1.10.10 删掉了整批 `data-dashboard-sidebar / -header / -logo-* / -nav-icon / -nav-label` 钩子，
界面风格变成三档（modern=0 / future-retro=1 / millennium=2，默认千禧），设置 API 也换了 ——
旧版注入虽在但整套失效，侧栏舱室面板因此消失。

- 脚本：设置接口换成 `GET /api/host/settings` + `PATCH /api/host/settings/appearance`；
  风格卡片按新版 `data-dashboard-option-card` 结构重建（图标块与选中角标同步适配）。
- 面板：锚点换成 `aside[data-observation-sidebar]`，插在导航区（`data-observation-settings`）之后，
  flex 吃掉导航与分割线之间的空白；折叠轨下整块隐藏；弃用 `data-lt-dock-fit` 标记。
- 外壳：侧栏恒深改走 `[data-observation-*]`（品牌块 / 导航键 / 分区标题 / 分割线）；
  logo 三格 mark 改成青黄红；顶栏相关规则删除（1.10.10 桌面没有独立顶栏）。
- 三色条：删顶栏上沿一条，主区左缘与品牌块左侧保留。
- preamble 的侧栏 token 作用域同步换成新侧栏选择器。

## 0.1.0

首个版本。

- 新增「孤星」界面风格卡片：未选中时界面与官方完全一致，选中后生效，点回官方任意一档即时恢复。
- 外壳与通用控件皮肤：侧栏恒深、卡片、按钮、输入、标签页、表格、徽标、开关、复选框、滑杆、进度、弹层、提示条。
- 青黄红三色条与主区同心轨道，可单独关闭。
- CRT 层：扫描线、暗角与颗粒，可调成「淡」或「关」。
- 侧栏舱室面板：把导航下方的空白用起来（雷达轨道、三路电平、任务钟、外露线缆），
  按可用高度逐级收起，导航放不下时整块消失，不占导航的位置；可单独关闭。
- 七个外观开关：橙、底色、三色条与轨道、CRT 层、密度、动效、侧栏舱室面板。
