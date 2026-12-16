"""孤星主题门控层：把主题 CSS 包进「已选中孤星」的专属选择器。

## 为什么用白名单法

排除法（`html:not([data-dashboard-style='future-retro'])`）在现代风格下必然全量覆盖，
用户没法选回「官方现代」。孤星主题从第一版起就用白名单：

    html[data-lt-theme='on']

只有用户在「设置 → 外观 → 界面风格」里显式选中「孤星」时，注入的脚本才把这个属性
写到 `<html>` 上。未选中时主题一条规则都不匹配，页面与官方完全一致。

## 选择器改写规则

- `html` / `:root` 开头的选择器：把门控拼在根复合选择器上；
- 其他选择器：前置 `html[data-lt-theme='on']` + 空格（后代关系）；
- `@media` / `@supports` / `@container` / `@layer`：递归处理内部规则，条件本身不动；
- `@keyframes` / `@font-face` / `@property` / `@charset` / `@import`：整体跳过。

正则解析 CSS 是刻意选择：主题 CSS 由本插件自己维护，不引第三方解析器。
代价是它假设选择器里不含 `}`、规则头不会出现在属性值里、注释不嵌套。
"""

from __future__ import annotations

import re

# 选中标记：由插件注入的脚本在用户选中孤星卡片时写到 <html> 上。
# 属性名带 lt- 前缀，避免与宿主的 data-dashboard-style 以及其他主题插件混淆。
GATE = "[data-lt-theme='on']"

_CONDITIONAL = re.compile(r"^@(media|supports|container|layer)\b", re.I)
_SKIP = re.compile(r"^@(keyframes|-webkit-keyframes|font-face|property|charset|import)\b", re.I)
_LEADING_COMMENT = re.compile(r"^(?:\s*/\*.*?\*/\s*)+", re.S)


def _gate_selector(sel: str) -> str:
    """给单个选择器加门控。html/:root 开头拼在根复合选择器上，其余前置。"""
    sel = sel.strip()
    if not sel:
        return sel
    m = re.match(r"^(html|:root)((?:\.[\w-]+|\[[^\]]*\]|:[\w-]+(?:\([^)]*\))?)*)", sel)
    if m:
        root, tail = m.group(1), m.group(2)
        rest = sel[m.end():]
        return f"{root}{tail}{GATE}{rest}"
    return f"html{GATE} {sel}"


def _gate_selector_list(sel_list: str) -> str:
    """逗号分隔的选择器列表逐条门控。"""
    return ",\n".join(_gate_selector(s) for s in sel_list.split(","))


def gate_css(css: str) -> str:
    """把整份 CSS 的每条规则门控到「用户已选中孤星」。"""
    out: list[str] = []
    i, n = 0, len(css)
    while i < n:
        if css.startswith("/*", i):
            end = css.find("*/", i + 2)
            end = n if end < 0 else end + 2
            out.append(css[i:end])
            i = end
            continue
        brace = css.find("{", i)
        if brace < 0:
            out.append(css[i:])
            break
        head = css[i:brace]
        head_code = _LEADING_COMMENT.sub("", head).strip()
        depth, j = 1, brace + 1
        while j < n and depth:
            if css[j] == "{":
                depth += 1
            elif css[j] == "}":
                depth -= 1
            j += 1
        body = css[brace + 1:j - 1]
        if _SKIP.match(head_code):
            out.append(head + "{" + body + "}")
        elif _CONDITIONAL.match(head_code):
            out.append(head + "{" + gate_css(body) + "}")
        elif head_code.startswith("@"):
            out.append(head + "{" + body + "}")
        else:
            m = re.search(r"([^{}]*)$", head)
            sel_part = m.group(1) if m else head
            prefix = head[:len(head) - len(sel_part)]
            cm = None
            for cm in re.finditer(r"/\*.*?\*/", sel_part, re.S):
                pass
            if cm:
                sel = sel_part[cm.end():]
                out.append(prefix + sel_part[:cm.end()] + _gate_selector_list(sel) + "{" + body + "}")
            else:
                out.append(prefix + _gate_selector_list(sel_part) + "{" + body + "}")
        i = j
    return "".join(out)


def gate_preamble(preamble: str) -> str:
    """preamble 的变量声明同样要门控。

    未选中时这些 --lt-* 变量不该存在，否则宿主侧若有同名引用会拿到我们的值。
    """
    return gate_css(preamble)
