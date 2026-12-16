# 孤星主题字体资源

这里的两套字体都以 WOFF2 随插件分发，运行时不访问外部字体 CDN。`lt_variants.py` 在生成注入样式时把它们编码成 data URI，因为 `<style>` 最终位于 dashboard 的 `dist/index.html`，相对路径不指向插件目录。

| 用途 | 样式家族 | 实际字体 | 来源与许可 |
|---|---|---|---|
| 标题、品牌、子标题 | `Lone Trail Futura` | Jost Variable（拉丁子集，wght 100–900，正体 + 斜体） | `@fontsource-variable/jost@5.3.1` 的 `jost-latin-wght-normal.woff2`、`jost-latin-wght-italic.woff2`；上游 <https://github.com/indestructible-type/Jost>；SIL OFL-1.1，见 `Jost-OFL-LICENSE.txt` |
| 正文与控件 | `Lone Trail Helvetica` | TeX Gyre Heros 2.609（Regular / Bold / Italic / Bold Italic） | GUST e-foundry 官方 OTF 包 `tg_heros-otf-2_609-31_03_2026.zip`（<https://www.gust.org.pl/projects/e-foundry/tex-gyre/heros>）；GUST Font License，见 `GUST-FONT-LICENSE.txt` |

## 为什么是这两款

- 没有把系统商业字体文件放进插件。Jost 是受 1920 年代几何无衬线启发的开源字体，作为 Futura 风格的替代；TeX Gyre Heros 从 URW Nimbus Sans 衍生，是常用的开源 Helvetica 替代。
- Jost 使用 Fontsource 已提供的拉丁子集可变字体，未改动字形；Fontsource 包版本 5.3.1，元数据上游版本 v20。
- TeX Gyre Heros 从官方 OTF 用 fontTools 仅转为 WOFF2（无损格式重打包，未改轮廓、未重命名内部字体）；目标文件为 `texgyreheros-*.woff2`。
- 中文、日文、韩文不在上述两个拉丁字体覆盖内，由主题字体栈里的 Microsoft YaHei UI / Microsoft YaHei / Noto Sans SC 等系统 CJK 字体承接。
