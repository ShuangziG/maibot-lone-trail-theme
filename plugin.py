"""孤星 WebUI 主题（LONE TRAIL）。

母题：原子朋克 / 磁带未来主义 / NASA 朋克 —— 炭灰舱壁、米白字、青黄红三色竖条，
橙色只留给可操作与当前项；侧栏恒深，整页叠一层 CRT 扫描线、暗角与颗粒。

注入方式（L2 注入式）：不改 dashboard 的 JS 构建产物、不改资产文件名，只往
dist/index.html 注入一段受控样式块、一段脚本，以及 <html> 上的分支属性。
dashboard 升级后重新注入即可。

主题是一个**可选项**，不是替代品：
- 全部样式挂在 `html[data-lt-theme='on']` 下，未选中时一条规则都不匹配；
- 注入的 `theme/lt-theme.js` 在「设置 → 外观 → 界面风格」卡片组里追加一张卡（孤星），
  选中态存 localStorage 键 `lt-theme.style-active`；
- 选中时把服务端 `webui_style` 切成 0（现代）当骨架，切走时自动让位。

七个外观开关在 WebUI 插件配置页调整，热更新即时重注入。
"""

import logging
import re
from pathlib import Path
from typing import Any, ClassVar

from maibot_sdk import MaiBotPlugin, PluginConfigBase
from maibot_sdk.types import CONFIG_RELOAD_SCOPE_SELF

try:
    from .lt_config import SUPPORTED_CONFIG_VERSION, LoneTrailThemeConfig
    from .lt_stylegate import gate_css, gate_preamble
    from .lt_variants import build_preamble, resolve, variant_attrs
except ImportError:  # 平铺加载兜底（真机 Runner 是包式加载）
    from lt_config import SUPPORTED_CONFIG_VERSION, LoneTrailThemeConfig
    from lt_stylegate import gate_css, gate_preamble
    from lt_variants import build_preamble, resolve, variant_attrs

# 配置版本锚点：与 lt_config.SUPPORTED_CONFIG_VERSION / _manifest.json 同步。
# 运行时自检配置模型确实携带该字段（Runner 硬性要求）。
EXPECTED_CONFIG_VERSION = SUPPORTED_CONFIG_VERSION
_PLUGIN_DEFAULTS = LoneTrailThemeConfig().model_dump()["plugin"]
assert _PLUGIN_DEFAULTS["config_version"] == EXPECTED_CONFIG_VERSION, \
    "plugin.config_version 与插件版本不同步"

logger = logging.getLogger(__name__)

STYLE_ID = "lone-trail-theme-style"
SCRIPT_ID = "lone-trail-theme-script"
STYLE_RE = re.compile(rf"\n?<style id=\"{STYLE_ID}\"[^>]*>.*?</style>", re.S)
SCRIPT_RE = re.compile(rf"\n?<script id=\"{SCRIPT_ID}\"[^>]*>.*?</script>", re.S)
# <html> 上的分支属性，卸载/停用时逐个摘除。
# data-lt-theme 由注入的脚本在运行时写 on/off；其余四个由本文件按配置写入。
HTML_ATTR_RE = re.compile(r"\s+data-lt-(?:theme|stripe|crt|motion|dock)=\"[^\"]*\"")
HTML_TAG_RE = re.compile(r"<html\b[^>]*>", re.I)

ASSET_DIR = Path(__file__).parent / "theme"
CSS_PARTS_DIR = ASSET_DIR / "parts"
SCRIPT_FILE = ASSET_DIR / "lt-theme.js"


def load_theme_css() -> str:
    """按文件名顺序拼接 theme/parts/*.css（顺序即级联）。"""
    return "".join(p.read_text(encoding="utf-8") for p in sorted(CSS_PARTS_DIR.glob("*.css")))


def load_theme_js() -> str:
    """读取插卡脚本。缺失时返回空串，主题退化为「只能在配置页开关」。"""
    if not SCRIPT_FILE.is_file():
        logger.warning("[lone-trail-theme] 找不到 %s，跳过脚本注入", SCRIPT_FILE)
        return ""
    return SCRIPT_FILE.read_text(encoding="utf-8")


class LoneTrailThemePlugin(MaiBotPlugin):
    """管理 index.html 里的孤星样式块、脚本与分支属性。"""

    config_model: ClassVar[type[PluginConfigBase] | None] = LoneTrailThemeConfig

    async def on_load(self) -> None:
        self._apply()

    async def on_unload(self) -> None:
        removed = self._remove()
        self.ctx.logger.info("[lone-trail-theme] 卸载完成，移除注入=%s；请刷新 WebUI", removed)

    async def on_config_update(self, scope: str, config_data: dict[str, Any], version: str) -> None:
        del config_data, version
        if scope == CONFIG_RELOAD_SCOPE_SELF:
            self._apply()

    # ------------------------------------------------------------------ 内部

    def _dist_index(self) -> Path:
        from maibot_dashboard import get_dist_path

        return Path(get_dist_path()).resolve() / "index.html"

    def _variant(self) -> dict:
        ap = self.config.appearance
        return resolve(ap.accent, ap.tone, ap.density)

    def _build_style(self, variant: dict) -> str:
        """样式块 = 变量 preamble + 主题样式表，全部经「已选中」门控。"""
        return gate_preamble(build_preamble(variant)) + "\n" + gate_css(load_theme_css())

    @staticmethod
    def _strip_injections(html: str) -> str:
        """摘掉本插件的全部注入：style 块 + script 块 + html 分支属性。"""
        html = STYLE_RE.sub("", html)
        html = SCRIPT_RE.sub("", html)
        m = HTML_TAG_RE.search(html)
        if m:
            tag = HTML_ATTR_RE.sub("", m.group(0))
            html = html[:m.start()] + tag + html[m.end():]
        return html

    @staticmethod
    def _set_html_attrs(html: str, attrs: str) -> str:
        """把分支属性写进 <html> 标签（先摘旧值再写新值）。"""
        m = HTML_TAG_RE.search(html)
        if not m:
            return html
        tag = HTML_ATTR_RE.sub("", m.group(0))
        tag = tag[:-1] + attrs + ">"
        return html[:m.start()] + tag + html[m.end():]

    def _apply(self) -> None:
        try:
            index = self._dist_index()
        except Exception as exc:
            self.ctx.logger.warning("[lone-trail-theme] 无法定位 dashboard dist：%s", exc)
            return
        if not index.is_file():
            self.ctx.logger.warning("[lone-trail-theme] 找不到 dashboard 的 index.html：%s", index)
            return

        html = index.read_text(encoding="utf-8")
        html_without = self._strip_injections(html)

        if not self.config.plugin.enabled:
            if html_without != html:
                index.write_text(html_without, encoding="utf-8")
                self.ctx.logger.info("[lone-trail-theme] 插件已停用，注入内容已移除")
            return

        if "</head>" not in html_without:
            self.ctx.logger.warning("[lone-trail-theme] index.html 缺少 </head>，跳过注入")
            return

        ap = self.config.appearance
        variant = self._variant()
        style_tag = (
            f'\n<style id="{STYLE_ID}" data-plugin="maibot-lone-trail-theme">\n'
            f"{self._build_style(variant)}</style>"
        )
        script_src = load_theme_js()
        script_tag = (
            f'\n<script id="{SCRIPT_ID}" data-plugin="maibot-lone-trail-theme">\n'
            f"{script_src}</script>"
            if script_src
            else ""
        )
        updated = html_without.replace("</head>", f"{style_tag}{script_tag}</head>", 1)
        updated = self._set_html_attrs(updated, variant_attrs(ap.stripe, ap.crt, ap.motion, ap.dock))

        if updated == html:
            self.ctx.logger.info("[lone-trail-theme] 注入内容已是最新")
            return
        index.write_text(updated, encoding="utf-8")
        self.ctx.logger.info(
            "[lone-trail-theme] 主题已注入（accent=%s tone=%s stripe=%s crt=%s density=%s motion=%s dock=%s，脚本=%s）",
            variant["accent"], variant["tone"], ap.stripe, ap.crt, variant["density"], ap.motion, ap.dock,
            "已注入" if script_src else "缺失",
        )

    def _remove(self) -> bool:
        try:
            index = self._dist_index()
        except Exception:
            return False
        if not index.is_file():
            return False
        html = index.read_text(encoding="utf-8")
        cleaned = self._strip_injections(html)
        if cleaned == html:
            return False
        index.write_text(cleaned, encoding="utf-8")
        return True


def create_plugin() -> LoneTrailThemePlugin:
    """Runner 加载入口。"""
    return LoneTrailThemePlugin()
