"""孤星主题配置模型。

七个外观开关：accent / tone / stripe / crt / density / motion / dock，全部是 Literal 枚举，
WebUI 配置页按枚举渲染下拉框。取值统一来自 lt_variants（DEFAULTS 是默认值唯一出处，
与 resolve 的非法值回退共用一处）。

WebUI 中文化约定：
- 字段标签：json_schema_extra 的 "label"；
- 下拉选项显示名：json_schema_extra 的 "i18n"，键 "choice:<枚举值>"；
- 字段说明文字：前端只渲染 hint，不渲染 description，故说明放 "hint"。
"""

from typing import Literal

from maibot_sdk import Field, PluginConfigBase

try:
    from .lt_variants import DEFAULTS
except ImportError:  # 平铺加载兜底（真机 Runner 是包式加载）
    from lt_variants import DEFAULTS

SUPPORTED_CONFIG_VERSION = "0.3.1"  # 与 _manifest.json 的 version 保持同步


class PluginSectionConfig(PluginConfigBase):
    """插件启用状态与配置版本。"""

    __ui_label__ = "插件"
    __ui_icon__ = "package"
    __ui_order__ = 0
    __ui_i18n__ = {
        "zh-CN": {"title": "插件", "description": "插件启用状态与配置版本。"},
        "en-US": {"title": "Plugin", "description": "Plugin enable state and config version."},
    }

    enabled: bool = Field(
        default=True,
        description="是否启用主题（关闭后移除注入，恢复官方外观）",
        json_schema_extra={
            "label": "启用主题",
            "hint": "关闭后移除注入，恢复官方外观",
            "i18n": {
                "zh-CN": {"label": "启用主题", "hint": "关闭后移除注入，恢复官方外观"},
                "en-US": {
                    "label": "Enable theme",
                    "hint": "Removes the injection and restores the official look when off",
                },
            },
        },
    )
    config_version: str = Field(
        default=SUPPORTED_CONFIG_VERSION,
        description="配置版本（与插件版本同步）",
        json_schema_extra={"hidden": True, "disabled": True},
    )


class AppearanceConfig(PluginConfigBase):
    """外观：七个开关决定主题变体。

    在「设置 → 外观 → 界面风格」里选中「孤星」后主题才生效；点回官方任一档即时让位。
    """

    __ui_label__ = "外观"
    __ui_icon__ = "palette"
    __ui_order__ = 1
    __ui_i18n__ = {
        "zh-CN": {
            "title": "外观",
            "description": "七个开关决定主题变体。在「界面风格」里选中孤星后生效。",
        },
        "en-US": {
            "title": "Appearance",
            "description": "Seven switches select the variant. Takes effect after picking Lone Trail under Interface Style.",
        },
    }

    accent: Literal["orange", "ember", "flare"] = Field(
        default=DEFAULTS["accent"],
        description="橙：orange(标准 #F0682A) / ember(深橙 #D94A16) / flare(亮橙 #FF7E3D)",
        json_schema_extra={
            "label": "橙",
            "hint": "只给可操作和当前项：主按钮、当前导航、开关、进度。橙底上的字恒为墨色",
            "i18n": {
                "zh-CN": {
                    "label": "橙",
                    "hint": "只给可操作和当前项：主按钮、当前导航、开关、进度。橙底上的字恒为墨色",
                    "choice:orange": "标准橙（#F0682A）",
                    "choice:ember": "深橙（#D94A16）",
                    "choice:flare": "亮橙（#FF7E3D）",
                },
                "en-US": {
                    "label": "Orange",
                    "hint": "Reserved for actions and current items: primary buttons, active nav, switches, progress",
                    "choice:orange": "Standard (#F0682A)",
                    "choice:ember": "Ember (#D94A16)",
                    "choice:flare": "Flare (#FF7E3D)",
                },
            },
        },
    )
    tone: Literal["void", "slate", "carbon"] = Field(
        default=DEFAULTS["tone"],
        description="底色：void(孤星本家：泛黄聚酯白 / 纯黑) / slate(冷调灰白 / 蓝黑) / carbon(暖调沙色 / 暖黑)",
        json_schema_extra={
            "label": "底色",
            "hint": "浅色是活动主页那套泛黄的白，深色是 S 关那套无尽黑夜；只影响背景与面板，文字跟着底走。侧栏始终是深色",
            "i18n": {
                "zh-CN": {
                    "label": "底色",
                    "hint": "浅色是活动主页那套泛黄的白，深色是 S 关那套无尽黑夜；只影响背景与面板，文字跟着底走。侧栏始终是深色",
                    "choice:void": "孤星本家（泛黄聚酯白 / 纯黑）",
                    "choice:slate": "冷调（灰白 / 蓝黑）",
                    "choice:carbon": "暖调（沙色 / 暖黑）",
                },
                "en-US": {
                    "label": "Tone",
                    "hint": "Light is the yellowed paper of the event page, dark is the endless night of the S stages; backgrounds and panels only, text follows. The sidebar is always dark",
                    "choice:void": "Lone Trail (yellowed polyester white / black)",
                    "choice:slate": "Cool (grey white / blue black)",
                    "choice:carbon": "Warm (sand / warm black)",
                },
            },
        },
    )
    stripe: Literal["on", "off"] = Field(
        default="on",
        description="三色条与高度计：on(青黄红竖条 + 天幕半调 + 右缘高度计) / off(只要底板皮肤)",
        json_schema_extra={
            "label": "三色条与高度计",
            "hint": "关掉后只保留配色与控件皮肤，页面上不再有青黄红竖条、天幕半调与右缘那把高度计",
            "i18n": {
                "zh-CN": {
                    "label": "三色条与高度计",
                    "hint": "关掉后只保留配色与控件皮肤，页面上不再有青黄红竖条、天幕半调与右缘那把高度计",
                    "choice:on": "开",
                    "choice:off": "关",
                },
                "en-US": {
                    "label": "Stripes and altimeter",
                    "hint": "Off keeps colors and control skin only",
                    "choice:on": "On",
                    "choice:off": "Off",
                },
            },
        },
    )
    crt: Literal["on", "soft", "off"] = Field(
        default="on",
        description="胶片层：on(扫描线 + 柱镜光栅 + 暗角 + 颗粒) / soft(淡扫描线 + 暗角) / off(关)",
        json_schema_extra={
            "label": "胶片层",
            "hint": "扫描线、柱镜光栅、暗角与颗粒叠在整页之上，不拦截点击。浓度本来就压得很低，长时间阅读可调成「淡」或「关」",
            "i18n": {
                "zh-CN": {
                    "label": "胶片层",
                    "hint": "扫描线、柱镜光栅、暗角与颗粒叠在整页之上，不拦截点击。浓度本来就压得很低，长时间阅读可调成「淡」或「关」",
                    "choice:on": "开（扫描线 + 光栅 + 暗角 + 颗粒）",
                    "choice:soft": "淡（淡扫描线 + 暗角）",
                    "choice:off": "关",
                },
                "en-US": {
                    "label": "Film layer",
                    "hint": "Scanlines, lenticular grating, vignette and grain over the page; never blocks clicks",
                    "choice:on": "On (scanlines + grating + vignette + grain)",
                    "choice:soft": "Soft (faint scanlines + vignette)",
                    "choice:off": "Off",
                },
            },
        },
    )
    density: Literal["compact", "normal"] = Field(
        default=DEFAULTS["density"],
        description="密度：compact(紧凑) / normal(标准)。同时缩放字号与间距",
        json_schema_extra={
            "label": "密度",
            "hint": "同时缩放字号与间距",
            "i18n": {
                "zh-CN": {
                    "label": "密度",
                    "hint": "同时缩放字号与间距",
                    "choice:compact": "紧凑",
                    "choice:normal": "标准",
                },
                "en-US": {
                    "label": "Density",
                    "hint": "Scales font sizes and spacing together",
                    "choice:compact": "Compact",
                    "choice:normal": "Normal",
                },
            },
        },
    )
    motion: Literal["full", "calm"] = Field(
        default="full",
        description="动效：full(全开) / calm(平静：全部过渡与动画关掉)",
        json_schema_extra={
            "label": "动效",
            "hint": "平静档关掉全部过渡与动画",
            "i18n": {
                "zh-CN": {
                    "label": "动效",
                    "hint": "平静档关掉全部过渡与动画",
                    "choice:full": "全开",
                    "choice:calm": "平静",
                },
                "en-US": {
                    "label": "Motion",
                    "hint": "Calm removes all transitions and animations",
                    "choice:full": "Full",
                    "choice:calm": "Calm",
                },
            },
        },
    )
    dock: Literal["on", "off"] = Field(
        default="on",
        description="侧栏高度计面板：on(把导航下方的空白用起来) / off(侧栏只留导航)",
        json_schema_extra={
            "label": "侧栏高度计面板",
            "hint": "侧栏导航下方的空白里放一把高度计（6152 已知极限 → 6972 星荚，尺顶是孤星）、万星园环形图纸与任务钟；导航放不下时自动收起，不占导航的位置",
            "i18n": {
                "zh-CN": {
                    "label": "侧栏高度计面板",
                    "hint": "侧栏导航下方的空白里放一把高度计（6152 已知极限 → 6972 星荚，尺顶是孤星）、万星园环形图纸与任务钟；导航放不下时自动收起，不占导航的位置",
                    "choice:on": "开",
                    "choice:off": "关",
                },
                "en-US": {
                    "label": "Sidebar altimeter panel",
                    "hint": "Fills the blank space under the sidebar nav with an altimeter (6152 known limit to 6972 starpod, the lone star on top), the ring blueprint and a mission clock; collapses by itself when the nav needs the room",
                    "choice:on": "On",
                    "choice:off": "Off",
                },
            },
        },
    )


class LoneTrailThemeConfig(PluginConfigBase):
    plugin: PluginSectionConfig = Field(default_factory=PluginSectionConfig)
    appearance: AppearanceConfig = Field(default_factory=AppearanceConfig)
