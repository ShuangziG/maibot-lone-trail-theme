"""孤星主题：外观变体 → CSS 变量 preamble。

母题取自《明日方舟》四周年活动「孤星 / LONE TRAIL」：

  * 浅色 = 活动主页那套「微微泛黄的聚酯白」：米白纸面、暖墨字、青黄红三色条，
    橙色只留给可操作与当前项（莱茵生命一脉相承的「机械交互高亮橙」）；
  * 深色 = S 关那套「无尽黑夜里的极简白色符号」：近黑底、米白字，三色只留在条纹上；
  * 两种模式共用同一组叙事母题 —— 右缘一把高度计（6152 已知极限 / 6972 星荚）、
    顶上一道半调天幕、胶片偏绿的渐变，以及刻度顶端那颗「孤星」。

纪律：
  1. 变量块必须带 !important —— 宿主把 --color-* / --layout-* / --animation-* 写成
     <html> 行内样式，行内声明在层叠里最优先，普通选择器压不住。
  2. 主题 CSS 里不写死可配置的值，只写 var(--lt-*, 兜底)，让 preamble 成为唯一真相来源。
  3. 每个开关都必须真的产出被消费的 token，否则配置页那个开关是装饰品。

色盘只有四种角色：纸（底）/ 墨（字）/ 橙（可操作）/ 青黄红（三色条），
外加一层「胶片偏色」只出现在渐变与光晕里，不进门当文字色。
橙色只做填充，不做正文文字色 —— 橙底上的字恒用 --lt-on-accent（墨）。
"""

from __future__ import annotations

from base64 import b64encode
from pathlib import Path
from typing import Any

# ---- 橙：三档，同色相不同明度。橙底上的字恒为墨 ----
ACCENTS: dict[str, dict[str, str]] = {
    "orange": {"accent": "#F0682A", "accent_deep": "#B8431A"},
    "ember": {"accent": "#D94A16", "accent_deep": "#9C320D"},
    "flare": {"accent": "#FF7E3D", "accent_deep": "#C4551F"},
}

# ---- 底色：三档 × 浅/深两套。墨色跟着纸走，保证对比度 ----
# 浅色三档都是「泛黄的白」，只在冷暖上分开；深色三档都是「无尽黑夜」，只在偏色上分开。
TONES: dict[str, dict[str, dict[str, str]]] = {
    # 孤星本家：泛黄聚酯白 ↔ 纯黑
    "void": {
        "light": {
            "paper": "#ECE7DA", "paper2": "#E1DBCB", "panel": "#F5F1E7", "well": "#FBF8F1",
            "ink": "#1A1A18", "ink2": "#5C584F", "line": "#CEC7B6", "line2": "#A69F8D",
        },
        "dark": {
            "paper": "#0A0A0B", "paper2": "#131315", "panel": "#0F0F11", "well": "#050506",
            "ink": "#F4F1E8", "ink2": "#9C9A92", "line": "#242428", "line2": "#3A3A40",
        },
    },
    # 冷调：灰白 ↔ 蓝黑
    "slate": {
        "light": {
            "paper": "#E6E7E6", "paper2": "#DADCDC", "panel": "#F2F3F3", "well": "#FAFAFA",
            "ink": "#15171A", "ink2": "#51565C", "line": "#C5C9CC", "line2": "#979CA2",
        },
        "dark": {
            "paper": "#0A0C0F", "paper2": "#12161B", "panel": "#0E1115", "well": "#05070A",
            "ink": "#EEF0F2", "ink2": "#9AA1AA", "line": "#212730", "line2": "#353D48",
        },
    },
    # 暖调：沙色 ↔ 暖黑
    "carbon": {
        "light": {
            "paper": "#EFE9DC", "paper2": "#E5DDCB", "panel": "#F8F3E8", "well": "#FDFAF3",
            "ink": "#1C1915", "ink2": "#615A4D", "line": "#D3CAB6", "line2": "#AC9F86",
        },
        "dark": {
            "paper": "#0C0B09", "paper2": "#161411", "panel": "#12110E", "well": "#070605",
            "ink": "#F3EFE4", "ink2": "#A59E90", "line": "#292520", "line2": "#3E382F",
        },
    },
}

# ---- 密度：真正可被 CSS 消费的一组尺度 ----
DENSITIES: dict[str, dict[str, str]] = {
    "compact": {
        "scale": "0.9375",
        "gap_xs": "4px", "gap_sm": "8px", "gap_md": "12px",
        "gap_lg": "18px", "gap_xl": "26px",
        "pad_card": "14px 18px", "pad_row": "9px 14px", "pad_btn": "8px 14px",
        "lead": "1.55",
    },
    "normal": {
        "scale": "1",
        "gap_xs": "6px", "gap_sm": "12px", "gap_md": "18px",
        "gap_lg": "26px", "gap_xl": "36px",
        "pad_card": "20px 26px", "pad_row": "13px 20px", "pad_btn": "11px 20px",
        "lead": "1.7",
    },
}

DEFAULTS = {"accent": "orange", "tone": "void", "density": "normal"}

STRIPES = ("on", "off")
CRTS = ("on", "soft", "off")
MOTIONS = ("full", "calm")
DOCKS = ("on", "off")

# ---- 三色条：青 / 黄 / 红。浅色下换成压暗一档的「墨色版」保证对比度 ----
CREAM = "#F4F1E8"
TEAL, AMBER, CRIMSON = "#6FC2BF", "#E3A72F", "#C0272D"
TEAL_INK, AMBER_INK, CRIMSON_INK = "#2F8F8C", "#B8801A", "#C0272D"

# ---- 胶片偏色（PV 里那层「时代剪影」的绿）：只进渐变与光晕，不当文字色 ----
CAST_LIGHT = "#6E9C8A"
CAST_DARK = "#4A8273"

# ---- 字体栈：随包内嵌开源 Web 字体为主，系统字体兜底 ----
# 标题 / 品牌：Futura 风格，内嵌 Jost（OFL-1.1；Futura 启发的几何无衬线）。
# 正文：Helvetica 风格，内嵌 TeX Gyre Heros（GFL；由 URW Nimbus Sans 衍生，Helvetica 替代）。
# 两款都是开源字体，不冒充系统里的商业字体；中文由系统 CJK 字体接力。
_FONT_DIR = Path(__file__).resolve().parent / "theme" / "fonts"
_FUTURA_FAMILY = "Lone Trail Futura"
_HELVETICA_FAMILY = "Lone Trail Helvetica"
_FONT_FALLBACK_CJK = '"Microsoft YaHei UI","Microsoft YaHei","Noto Sans SC",sans-serif'
_DISPLAY = (
    f'"{_FUTURA_FAMILY}",Futura,"{_HELVETICA_FAMILY}","Helvetica Neue",Helvetica,Arial,'
    f"{_FONT_FALLBACK_CJK}"
)
_SUB = _DISPLAY
_BASE = (
    f'"{_HELVETICA_FAMILY}","Helvetica Neue",Helvetica,Arial,'
    f"{_FONT_FALLBACK_CJK}"
)
_CODE = '"Cascadia Mono","Consolas","JetBrains Mono","Courier New",monospace'


def _font_face(family: str, filename: str, weight: str, style: str = "normal") -> str:
    """把一个 WOFF2 文件写成 data URI 的 @font-face；样式会注入到 dist/index.html，不能依赖相对 URL。"""
    path = _FONT_DIR / filename
    if not path.is_file():
        return ""
    encoded = b64encode(path.read_bytes()).decode("ascii")
    return (
        f'@font-face{{font-family:"{family}";font-style:{style};font-weight:{weight};'
        f'font-display:swap;src:url("data:font/woff2;base64,{encoded}") format("woff2");}}'
    )


def _font_faces() -> str:
    """Jost 两份可变字体（正体 / 斜体）+ Heros 四个静态字重；缺失的单个文件跳过。"""
    faces = [
        _font_face(_FUTURA_FAMILY, "jost-latin-wght-normal.woff2", "100 900"),
        _font_face(_FUTURA_FAMILY, "jost-latin-wght-italic.woff2", "100 900", "italic"),
        _font_face(_HELVETICA_FAMILY, "texgyreheros-regular.woff2", "400"),
        _font_face(_HELVETICA_FAMILY, "texgyreheros-bold.woff2", "700"),
        _font_face(_HELVETICA_FAMILY, "texgyreheros-italic.woff2", "400", "italic"),
        _font_face(_HELVETICA_FAMILY, "texgyreheros-bolditalic.woff2", "700", "italic"),
    ]
    faces = [face for face in faces if face]
    return ("\n".join(faces) + "\n") if faces else ""


def hex_to_hsl(hex_color: str) -> str:
    """#RRGGBB -> 'H S% L%'（宿主色彩管线消费的 HSL 三元组格式）。"""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    mx, mn = max(r, g, b), min(r, g, b)
    light = (mx + mn) / 2
    if mx == mn:
        hue = sat = 0.0
    else:
        d = mx - mn
        sat = d / (2 - mx - mn) if light > 0.5 else d / (mx + mn)
        if mx == r:
            hue = (g - b) / d + (6 if g < b else 0)
        elif mx == g:
            hue = (b - r) / d + 2
        else:
            hue = (r - g) / d + 4
        hue /= 6
    return f"{hue * 360:.1f} {sat * 100:.1f}% {light * 100:.1f}%"


def rgba(hex_color: str, alpha: float) -> str:
    """#RRGGBB -> 'rgba(r,g,b,a)'。分片里不允许写死色值，半透明层都在这里算。"""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha:g})"


def resolve(accent: str, tone: str, density: str) -> dict[str, Any]:
    """把三个开关解析成完整变体字典；非法值一律回退 DEFAULTS，绝不抛异常。"""
    a = ACCENTS.get(accent, ACCENTS[DEFAULTS["accent"]])
    t = TONES.get(tone, TONES[DEFAULTS["tone"]])
    d = DENSITIES.get(density, DENSITIES[DEFAULTS["density"]])
    return {
        "accent": accent if accent in ACCENTS else DEFAULTS["accent"],
        "tone": tone if tone in TONES else DEFAULTS["tone"],
        "density": density if density in DENSITIES else DEFAULTS["density"],
        "accent_hex": a["accent"],
        "accent_deep": a["accent_deep"],
        "light": dict(t["light"]),
        "dark": dict(t["dark"]),
        **d,
    }


def _chart_series(c: dict[str, str], *, light: bool) -> list[str]:
    """图表五席：1=黄 2=青 3=墨 4=红 5=次墨。

    两色序列（输入/输出）在两种模式下都是「一暖一冷」，同一张图里永远分得开；
    每套都从本模式的墨取色，不写死另一模式的色阶。
    """
    if light:
        return [AMBER_INK, TEAL_INK, c["ink"], CRIMSON_INK, c["ink2"]]
    return [AMBER, TEAL, c["ink"], CRIMSON, c["ink2"]]


def _color_block(c: dict[str, str], accent: str, *, light: bool) -> str:
    """宿主 token 覆盖：--color-*（HSL 裸分量）与无前缀别名两层，全部 !important。

    primary 语义取**墨**而不是橙：宿主大量用 text-primary 渲染文字与图标，
    橙压纸只有约 3:1，不可读。橙只做填充（按钮、当前项、开关、进度）。
    """
    pairs = {
        "background": c["paper"], "foreground": c["ink"],
        "card": c["panel"], "card-foreground": c["ink"],
        "popover": c["panel"], "popover-foreground": c["ink"],
        "primary": c["ink"], "primary-foreground": c["paper"],
        "secondary": c["paper2"], "secondary-foreground": c["ink"],
        "muted": c["paper2"], "muted-foreground": c["ink2"],
        "accent": c["paper2"], "accent-foreground": c["ink"],
        "destructive": CRIMSON, "destructive-foreground": CREAM,
        "border": c["line"], "input": c["line"], "ring": accent,
    }
    out = []
    for name, value in pairs.items():
        hsl = hex_to_hsl(value)
        out.append(f"--color-{name}:{hsl} !important;--{name}:{hsl} !important;")
    out.append("--color-primary-gradient:none !important;--primary-gradient:none !important;")

    series = _chart_series(c, light=light)
    for i, value in enumerate(series, start=1):
        out.append(f"--color-chart-{i}:{hex_to_hsl(value)} !important;--chart-{i}:{value} !important;")
    # 这四个宿主没有定义，图表组件把它们直接当 SVG 的 fill / stroke 用 —— 必须给完整色值
    out.append(f"--color-requests:{series[0]} !important;--color-cost:{series[0]} !important;")
    out.append(f"--color-input_tokens:{series[0]} !important;--color-output_tokens:{series[1]} !important;")
    return "".join(out)


def build_preamble(variant: dict[str, Any]) -> str:
    """生成注入样式块开头的变量声明（html、html.dark、侧栏三块）。"""
    v = variant
    accent = v["accent_hex"]
    scale = float(v["scale"])

    shared = (
        # 形状：界面件是「小圆角卡片 + 胶囊」，不是直角
        "--visual-radius-sm:4px !important;--visual-radius-md:6px !important;"
        "--visual-radius-lg:8px !important;--visual-radius-xl:10px !important;"
        "--visual-radius-full:9999px !important;--radius:8px !important;"
        "--visual-shadow-sm:0 1px 2px rgba(0,0,0,.12) !important;"
        "--visual-shadow-md:0 2px 6px rgba(0,0,0,.16) !important;"
        "--visual-shadow-lg:0 6px 16px rgba(0,0,0,.2) !important;"
        "--visual-shadow-xl:0 12px 28px rgba(0,0,0,.26) !important;"
        # 字体与字号
        f"--typography-font-family-base:{_BASE} !important;"
        f"--typography-font-family-code:{_CODE} !important;"
        f"--typography-font-size-xs:{0.75 * scale:.4f}rem !important;"
        f"--typography-font-size-sm:{0.875 * scale:.4f}rem !important;"
        f"--typography-font-size-base:{1 * scale:.4f}rem !important;"
        f"--typography-font-size-lg:{1.125 * scale:.4f}rem !important;"
        f"--typography-font-size-xl:{1.25 * scale:.4f}rem !important;"
        f"--typography-font-size-2xl:{1.5 * scale:.4f}rem !important;"
        "--typography-font-weight-normal:400 !important;"
        "--typography-font-weight-medium:500 !important;"
        "--typography-font-weight-semibold:600 !important;"
        "--typography-font-weight-bold:700 !important;"
        "--typography-line-height-tight:1.25 !important;"
        "--typography-line-height-normal:1.55 !important;"
        "--typography-line-height-relaxed:1.75 !important;"
        "--typography-letter-spacing-tight:-0.01em !important;"
        "--typography-letter-spacing-normal:0em !important;"
        "--typography-letter-spacing-wide:0.12em !important;"
        # 间距
        f"--layout-space-xs:{0.5 * scale:.4f}rem !important;"
        f"--layout-space-sm:{0.75 * scale:.4f}rem !important;"
        f"--layout-space-md:{1 * scale:.4f}rem !important;"
        f"--layout-space-lg:{1.5 * scale:.4f}rem !important;"
        f"--layout-space-xl:{2 * scale:.4f}rem !important;"
        f"--layout-space-2xl:{3 * scale:.4f}rem !important;"
        # 动效：短、干脆
        "--animation-anim-duration-fast:120ms !important;"
        "--animation-anim-duration-normal:200ms !important;"
        "--animation-anim-duration-slow:320ms !important;"
        "--animation-anim-easing-default:cubic-bezier(0.2,0.7,0.2,1) !important;"
        "--animation-anim-easing-in:cubic-bezier(0.7,0,0.2,1) !important;"
        "--animation-anim-easing-out:cubic-bezier(0.16,1,0.3,1) !important;"
        "--animation-anim-easing-in-out:cubic-bezier(0.2,0.7,0.2,1) !important;"
        # 密度：主题自己的间距尺度
        f"--lt-gap-xs:{v['gap_xs']};--lt-gap-sm:{v['gap_sm']};"
        f"--lt-gap-md:{v['gap_md']};--lt-gap-lg:{v['gap_lg']};"
        f"--lt-gap-xl:{v['gap_xl']};"
        f"--lt-pad-card:{v['pad_card']};--lt-pad-row:{v['pad_row']};"
        f"--lt-pad-btn:{v['pad_btn']};--lt-lead:{v['lead']};"
        # 橙与三色：两套配色共用
        f"--lt-accent:{accent};--lt-accent-deep:{v['accent_deep']};"
        "--lt-on-accent:#15171A;"
        f"--lt-teal:{TEAL};--lt-amber:{AMBER};--lt-crimson:{CRIMSON};"
        # 字体栈（分片里用私有别名，改字体只改这一处）
        f"--lt-display:{_DISPLAY};--lt-sub:{_SUB};--lt-base:{_BASE};--lt-code:{_CODE};"
        # 侧栏恒深：两套模式共用同一组（深色圆角胶囊配米白字）
        "--lt-side-bg:#0C0C0E;--lt-side-ink:#F4F1E8;--lt-side-mute:#9C9A92;"
        "--lt-side-line:#242428;--lt-side-hover:#151518;"
        # 动效曲线
        "--lt-ease:cubic-bezier(0.2,0.7,0.2,1);"
    )

    def own(c: dict[str, str], *, light: bool) -> str:
        tri = (TEAL_INK, AMBER_INK, CRIMSON_INK) if light else (TEAL, AMBER, CRIMSON)
        cast = CAST_LIGHT if light else CAST_DARK
        return (
            f"--lt-paper:{c['paper']};--lt-paper-2:{c['paper2']};"
            f"--lt-panel:{c['panel']};--lt-well:{c['well']};"
            f"--lt-ink:{c['ink']};--lt-ink-2:{c['ink2']};"
            f"--lt-on-ink:{c['panel']};"
            f"--lt-line:{c['line']};--lt-line-2:{c['line2']};"
            f"--lt-teal-ink:{tri[0]};--lt-amber-ink:{tri[1]};--lt-crimson-ink:{tri[2]};"
            # 胶片层：扫描线、柱镜光栅、暗角、颗粒 —— 孤星界面是干净的，浓度一律压低
            f"--lt-scan:{'0.045' if light else '0.10'};"
            f"--lt-grate:{'0.02' if light else '0.035'};"
            f"--lt-vig:{'rgba(92,78,48,.16)' if light else 'rgba(0,0,0,.46)'};"
            f"--lt-grain-op:{'0.045' if light else '0.09'};"
            # 阴影：浅色是纸面上的一层暖灰，深色是黑里的一层黑
            f"--lt-shadow-card:{'0 1px 2px rgba(60,50,30,.07),0 6px 18px rgba(60,50,30,.05)' if light else '0 1px 2px rgba(0,0,0,.5),0 6px 18px rgba(0,0,0,.34)'};"
            f"--lt-shadow-float:{'0 10px 28px rgba(60,50,30,.16),0 2px 6px rgba(60,50,30,.10)' if light else '0 12px 32px rgba(0,0,0,.6),0 2px 6px rgba(0,0,0,.4)'};"
            # 天幕与高度计：半调点、刻度、孤星、光晕 —— 全部跟着本模式的墨走
            f"--lt-cast:{cast};"
            f"--lt-cast-soft:{rgba(cast, 0.16 if light else 0.14)};"
            f"--lt-dot:{rgba(c['ink'], 0.13 if light else 0.11)};"
            f"--lt-tick:{rgba(c['ink'], 0.26 if light else 0.24)};"
            f"--lt-star:{c['ink']};"
            f"--lt-star-halo:{rgba(c['ink'], 0.10 if light else 0.14)};"
        )

    # 侧栏恒深：在子树选择器上把宿主 token 与私有变量一起翻成深色。
    # 只翻 <html> 上的 token 不够 —— 浅色模式下侧栏里的 text-muted-foreground
    # 会继承浅色墨，压在深底上整片看不清。
    side = v["dark"]
    sidebar = (
        _color_block(side, accent, light=False)
        + "--lt-paper:var(--lt-side-bg);--lt-paper-2:var(--lt-side-hover);"
        "--lt-panel:var(--lt-side-hover);--lt-well:#060607;"
        "--lt-ink:var(--lt-side-ink);--lt-ink-2:var(--lt-side-mute);--lt-on-ink:var(--lt-side-bg);"
        "--lt-line:var(--lt-side-line);--lt-line-2:#3A3A40;"
        f"--lt-teal-ink:{TEAL};--lt-amber-ink:{AMBER};--lt-crimson-ink:{CRIMSON};"
        f"--lt-cast:{CAST_DARK};--lt-cast-soft:{rgba(CAST_DARK, 0.14)};"
        f"--lt-dot:{rgba(side['ink'], 0.13)};--lt-tick:{rgba(side['ink'], 0.24)};"
        "--lt-star:var(--lt-side-ink);--lt-star-halo:rgba(244,241,232,.14);"
    )

    light = _color_block(v["light"], accent, light=True)
    dark = _color_block(v["dark"], accent, light=False)
    return (
        _font_faces()
        + f"html{{{light}{shared}{own(v['light'], light=True)}}}\n"
        + f"html.dark{{{dark}{shared}{own(v['dark'], light=False)}}}\n"
        + f"html aside[data-observation-sidebar='true']{{{sidebar}}}\n"
    )


def variant_attrs(stripe: str, crt: str, motion: str, dock: str = "on") -> str:
    """<html> 上的分支属性，供 CSS 做开关（三色条与高度计 / 胶片层 / 动效 / 侧栏面板）。

    dock 带默认值：旧配置里没有这个键时按「开」处理，升级不会把面板悄悄关掉。
    """
    stripe = stripe if stripe in STRIPES else "on"
    crt = crt if crt in CRTS else "on"
    motion = motion if motion in MOTIONS else "full"
    dock = dock if dock in DOCKS else "on"
    return (
        f' data-lt-stripe="{stripe}" data-lt-crt="{crt}" data-lt-motion="{motion}" data-lt-dock="{dock}"'
    )
