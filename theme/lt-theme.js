/* 孤星主题运行时
 *
 * 只做四件事，全部围绕「让主题成为可选项」：
 *
 * 1. 在「设置 → 外观 → 界面风格」的卡片组里追加一张卡（孤星）；
 * 2. 把选中状态存进 localStorage，并写到 <html data-lt-theme="on|off">；
 * 3. 选中时把服务端 webui_style 切成 0（现代）当骨架，切走时自动让位；
 * 4. 选中时往侧栏工具区之前插一块高度计面板（.lt-dock），把导航下方的空白用起来。
 *
 * 为什么用脚本插卡：宿主把界面风格硬编码成三档（modern=0 / future-retro=1 /
 * millennium=2），没有给插件留注册接口。卡片组是「界面风格」标题后的 div.grid，
 * 里面是 button[data-dashboard-option-card][aria-pressed]，直接 append 一张
 * 结构相同、类名相同的卡即可。
 *
 * 服务端风格走 /api/host/settings：读 GET（{webui:{webui_style}}），
 * 写 PATCH /api/host/settings/appearance（{webui_style}）。旧的
 * /api/webui/config/bot* 在 1.10.10 里已经不存在。
 *
 * 脚本里不写内联样式：卡片的选中态颜色在 theme/parts/60-stylecard.css，
 * 面板的全部样式在 theme/parts/50-dock.css。
 */

(function () {
  'use strict'

  var CARD_ID = 'lt-theme-style-card'
  var GROUP_ATTR = 'data-lt-style-group'
  var ACTIVE_KEY = 'lt-theme.style-active'
  var TARGET_STYLE = 0 /* 现代 */

  /* 卡片样式：与宿主原生卡（data-dashboard-option-card）同一套类名，
   * 保证插进去的卡与原生卡长得一样 */
  var CARD_CLASS =
    'bg-card hover:border-primary/70 hover:bg-accent/40 flex items-start gap-3 rounded-lg border p-4 text-left transition-[background-color,border-color,box-shadow] [transition-duration:var(--motion-duration-fast)] [transition-timing-function:var(--motion-ease)]'
  var CARD_ACTIVE_CLASS = ' border-primary bg-primary/10 shadow-sm'
  var ICON_CLASS =
    'bg-background text-muted-foreground shrink-0 rounded-md border p-2 [&_svg]:h-5 [&_svg]:w-5'
  var ICON_ACTIVE_CLASS = ' border-primary bg-primary text-primary-foreground'

  /* 图标：青黄红三色竖条 + 一把高度计（虚线刻度，尺顶是孤星） */
  var ICON_SVG =
    '<svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 24 24" fill="none" aria-hidden="true">' +
    '<rect x="4" y="3" width="3.2" height="18" fill="#6FC2BF"/>' +
    '<rect x="8.4" y="3" width="3.2" height="18" fill="#E3A72F"/>' +
    '<rect x="12.8" y="3" width="3.2" height="18" fill="#C0272D"/>' +
    '<path d="M19.5 8v12.5" stroke="currentColor" stroke-width="1.3" stroke-dasharray="2 2"/>' +
    '<path d="M19.5 3v4.4M17.3 5.2h4.4" stroke="currentColor" stroke-width="1.3"/>' +
    '</svg>'

  /* ---------------------------------------------------------------- 状态 */

  function active() {
    try {
      return localStorage.getItem(ACTIVE_KEY) === '1'
    } catch (error) {
      return false
    }
  }

  function setActive(value) {
    try {
      localStorage.setItem(ACTIVE_KEY, value ? '1' : '0')
    } catch (error) {
      /* 隐私模式下仅本次会话生效：直接改 DOM，不落盘 */
    }
    apply()
    syncCard()
    syncDock()
  }

  /* 首帧就落属性，避免先闪一下官方样式再切过来。
   * 注意：这里必须同步执行，不能等 DOMContentLoaded。 */
  function apply() {
    document.documentElement.setAttribute('data-lt-theme', active() ? 'on' : 'off')
  }

  apply()

  /* ---------------------------------------------------------------- 服务端风格 */

  var styleInFlight = false

  function apiBase() {
    try {
      if (window.electronAPI && typeof window.electronAPI.getActiveBackendUrl === 'function') {
        return Promise.resolve(window.electronAPI.getActiveBackendUrl()).then(function (url) {
          return url || ''
        })
      }
    } catch (error) {
      /* 取不到就按同源处理 */
    }
    return Promise.resolve('')
  }

  function api(method, path, body) {
    return apiBase()
      .then(function (base) {
        var options = { method: method, credentials: 'include', cache: 'no-store', headers: {} }
        if (body !== undefined) {
          options.headers['Content-Type'] = 'application/json'
          options.body = JSON.stringify(body)
        }
        return fetch(base + path, options)
      })
      .then(function (resp) {
        if (!resp.ok) throw new Error(method + ' ' + path + ' -> ' + resp.status)
        return resp.json()
      })
  }

  /**
   * 与服务端界面风格对齐。
   * force=true：用户刚点了孤星卡片，把 webui_style 改成现代；
   * force=false：开机校验，若当前不是现代（用户选了官方另一档），
   *              说明主题不该叠在官方风格上，直接停用并交还界面。
   */
  function syncServerStyle(force) {
    if (styleInFlight || location.pathname.indexOf('/auth') === 0) return
    styleInFlight = true
    var release = function () {
      styleInFlight = false
    }
    api('GET', '/api/host/settings')
      .then(function (data) {
        var webui = (data && data.webui) || {}
        if (!('webui_style' in webui)) return null /* 宿主没同步这个字段：按现代处理 */
        if (Number(webui.webui_style) === TARGET_STYLE) return null
        if (!force) {
          console.info('[lone-trail-theme] 官方风格不是现代，孤星自动让位')
          setActive(false)
          return null
        }
        console.info('[lone-trail-theme] 选中孤星，界面风格切到现代')
        return api('PATCH', '/api/host/settings/appearance', { webui_style: TARGET_STYLE }).then(
          function () {
            location.reload()
          }
        )
      })
      .catch(function (error) {
        if (window.console && console.warn) {
          console.warn('[lone-trail-theme] 界面风格同步失败：' + error.message)
        }
      })
      .then(release, release)
  }

  /* ---------------------------------------------------------------- 卡片 */

  function el(tag, className, text) {
    var node = document.createElement(tag)
    if (className) node.className = className
    if (text !== undefined) node.textContent = text
    return node
  }

  /* 卡片组 = 文本为「界面风格」的 h3 的下一个兄弟节点（div.grid，里面是 button[aria-pressed]） */
  function styleGroup() {
    var heads = document.querySelectorAll('h3')
    for (var i = 0; i < heads.length; i++) {
      if (!/界面风格|Interface Style|インターフェース|인터페이스/.test(heads[i].textContent || '')) continue
      var group = heads[i].nextElementSibling
      if (group && group.querySelector('button[aria-pressed]')) return group
    }
    return null
  }

  function nativeCards(group) {
    return Array.prototype.filter.call(group.querySelectorAll(':scope > button[aria-pressed]'), function (card) {
      return card.id !== CARD_ID
    })
  }

  /* 选中孤星时把原生卡的选中态压掉（否则会两张卡同时高亮）。
   * React 重渲染会把它们改回去，所以 60-stylecard.css 里还有一条兜底规则。 */
  function dimNativeCards(group) {
    nativeCards(group).forEach(function (card) {
      card.setAttribute('aria-pressed', 'false')
      card.className = CARD_CLASS
      var box = card.querySelector(':scope > [data-option-part="icon"]')
      if (box) box.className = ICON_CLASS
      var mark = card.querySelector(':scope > [data-option-part="indicator"]')
      if (mark) {
        mark.setAttribute('data-selected', 'false')
        mark.innerHTML = ''
      }
    })
  }

  /* 选中角标：与原生卡同款（选中时是一只勾） */
  var CHECK_SVG =
    '<svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>'

  function syncCard() {
    var card = document.getElementById(CARD_ID)
    if (!card) return
    var isOn = active()
    card.setAttribute('aria-pressed', isOn ? 'true' : 'false')
    card.className = isOn ? CARD_CLASS + CARD_ACTIVE_CLASS : CARD_CLASS
    var icon = card.querySelector('[data-lt-part="icon"]')
    if (icon) icon.className = isOn ? ICON_CLASS + ICON_ACTIVE_CLASS : ICON_CLASS
    var mark = card.querySelector('[data-option-part="indicator"]')
    if (mark) {
      mark.setAttribute('data-selected', isOn ? 'true' : 'false')
      mark.innerHTML = isOn ? CHECK_SVG : ''
    }
    var group = card.parentElement
    if (isOn && group) dimNativeCards(group)
  }

  function buildCard() {
    var card = el('button', CARD_CLASS)
    card.type = 'button'
    card.id = CARD_ID
    card.setAttribute('aria-pressed', 'false')
    card.setAttribute('data-dashboard-option-card', 'true')

    var icon = el('span', ICON_CLASS)
    icon.setAttribute('data-option-part', 'icon')
    icon.setAttribute('data-lt-part', 'icon')
    icon.innerHTML = ICON_SVG

    var text = el('span', 'min-w-0 flex-1 space-y-1')
    text.appendChild(el('span', 'block font-semibold', '孤星'))
    text.appendChild(
      el('span', 'text-muted-foreground block text-sm', '泛黄米白与无尽黑夜：高度计、孤星与青黄红三色条')
    )

    var mark = el('span', '')
    mark.setAttribute('data-option-part', 'indicator')
    mark.setAttribute('aria-hidden', 'true')
    mark.setAttribute('data-selected', 'false')

    card.appendChild(icon)
    card.appendChild(text)
    card.appendChild(mark)

    card.addEventListener('click', function () {
      setActive(true)
      syncServerStyle(true)
    })
    return card
  }

  function ensureCard() {
    var group = styleGroup()
    if (!group) return
    group.setAttribute(GROUP_ATTR, 'true')
    if (document.getElementById(CARD_ID)) {
      syncCard()
      return
    }
    group.appendChild(buildCard())
    syncCard()
  }

  /* 用户点了原生卡之一 → 孤星自动让位。
   * 捕获阶段监听，保证在宿主自己的 handler 之前把标记清掉。 */
  function watchNativeCardClicks() {
    document.addEventListener(
      'click',
      function (event) {
        var target = event.target
        if (!target || !target.closest) return
        var card = target.closest('button[aria-pressed]')
        if (!card || card.id === CARD_ID) return
        if (!card.closest('[' + GROUP_ATTR + ']')) return
        if (!active()) return
        setActive(false)
      },
      true
    )
  }

  /* ---------------------------------------------------------------- 侧栏高度计面板 */

  /* 面板节点：样式全部写在 theme/parts/50-dock.css，这里只负责三件事 ——
   * 选中时插上、取消选中或开关关掉时摘掉、React 重建侧栏 DOM 后自己长回来。
   *
   * 1.10.10 的侧栏只有桌面一套（aside[data-observation-sidebar]，flex 纵向，
   * 导航区自带 max-height:42% 与内部滚动）。节点是装饰加一只任务钟，
   * aria-hidden 掉，不进无障碍树；面板高度由 flex 分配，放不下时由
   * 50-dock.css 的 @container 分级整层隐藏，从不从导航那里抢空间。
   *
   * 位置：挂在**工具区之前**（侧栏最底部），不插在导航区之后 ——
   * 聊天页的侧栏在导航区下面还有一整块会话列表，插在导航后面会把列表挤到面板底下。
   *
   * 高度读数（.lt-alt-num）是纯 CSS 的：50-dock.css 用 @property 把 --lt-alt 注册成
   * 可动画的整数，再用 counter() 取出来，所以这里只插一个空节点，不写任何文字。 */

  var DOCK_CLASS = 'lt-dock'
  var WEEKDAYS = ['日', '一', '二', '三', '四', '五', '六']

  function dockEnabled() {
    return document.documentElement.getAttribute('data-lt-dock') !== 'off'
  }

  function buildDock() {
    var root = el('div', DOCK_CLASS)
    root.setAttribute('aria-hidden', 'true')
    var body = el('div', 'lt-dock-body')

    var head = el('div', 'lt-dock-head')
    head.appendChild(el('span', 'lt-dock-name', 'LONE TRAIL'))
    head.appendChild(el('span', 'lt-dock-unit', 'PIONEER PROJECT · 4096'))
    body.appendChild(head)

    /* 高度计：左一把尺（刻度 / 6152 已知极限 / 6972 星荚 / 指针 / 孤星），右读数与环形图纸 */
    var alt = el('div', 'lt-alt')
    var scale = el('div', 'lt-alt-scale')
    scale.appendChild(el('i', 'lt-alt-star'))
    var mark6972 = el('span', 'lt-alt-mark m6972')
    mark6972.appendChild(el('b', '', '6972'))
    mark6972.appendChild(el('em', '', '星荚'))
    scale.appendChild(mark6972)
    var mark6152 = el('span', 'lt-alt-mark m6152')
    mark6152.appendChild(el('b', '', '6152'))
    mark6152.appendChild(el('em', '', '已知极限'))
    scale.appendChild(mark6152)
    scale.appendChild(el('i', 'lt-alt-pointer'))
    alt.appendChild(scale)

    var side = el('div', 'lt-alt-side')
    var read = el('div', 'lt-alt-read')
    read.appendChild(el('span', 'lt-alt-label', 'ALTITUDE'))
    read.appendChild(el('span', 'lt-alt-num'))
    read.appendChild(el('span', 'lt-alt-unit', 'm'))
    side.appendChild(read)
    var ring = el('div', 'lt-ring')
    var box = el('div', 'lt-ring-box')
    box.appendChild(el('i', 'lt-ring-o o1'))
    box.appendChild(el('i', 'lt-ring-o o2'))
    box.appendChild(el('i', 'lt-ring-o o3'))
    box.appendChild(el('i', 'lt-ring-eye'))
    ring.appendChild(box)
    ring.appendChild(el('span', 'lt-ring-no', '万星园 04'))
    side.appendChild(ring)
    alt.appendChild(side)
    body.appendChild(alt)

    /* 摩尔斯电码：·−·· −−− −· · 拼的是 LONE */
    var morse = el('div', 'lt-morse')
    morse.appendChild(el('span', '', '·−·· −−− −· ·'))
    body.appendChild(morse)

    var clock = el('div', 'lt-dock-read')
    var clockRow = el('div', 'lt-clock-row')
    clockRow.appendChild(el('span', 'lt-clock-tag', 'T+'))
    var time = el('span', 'lt-clock', '--:--:--')
    time.setAttribute('data-lt-part', 'clock')
    clockRow.appendChild(time)
    clockRow.appendChild(el('i', 'lt-clock-caret'))
    clock.appendChild(clockRow)
    var dateRow = el('div', 'lt-date-row')
    var date = el('span', 'lt-date', '----')
    date.setAttribute('data-lt-part', 'date')
    dateRow.appendChild(date)
    var mode = el('span', '', '—')
    mode.setAttribute('data-lt-part', 'mode')
    dateRow.appendChild(mode)
    clock.appendChild(dateRow)
    body.appendChild(clock)

    body.appendChild(el('div', 'lt-dock-foot'))
    root.appendChild(body)
    return root
  }

  /* 任务钟与模式：只在面板存在时每秒走一次；面板被摘掉就停掉定时器。
   * setText 只在值真的变了才写 —— 写 textContent 会触发 MutationObserver，
   * 无条件重写会自激成 180ms 一次的死循环。 */
  var clockTimer = null

  function pad(value) {
    return (value < 10 ? '0' : '') + value
  }

  function setText(node, value) {
    if (node.textContent !== value) node.textContent = value
  }

  function setPart(part, value) {
    Array.prototype.forEach.call(
      document.querySelectorAll('.' + DOCK_CLASS + ' [data-lt-part="' + part + '"]'),
      function (node) {
        setText(node, value)
      }
    )
  }

  function syncClock() {
    if (!document.querySelector('.' + DOCK_CLASS + ' [data-lt-part="clock"]')) {
      if (clockTimer) {
        clearInterval(clockTimer)
        clockTimer = null
      }
      return
    }
    var now = new Date()
    setPart('clock', pad(now.getHours()) + ':' + pad(now.getMinutes()) + ':' + pad(now.getSeconds()))
    setPart(
      'date',
      now.getFullYear() + '-' + pad(now.getMonth() + 1) + '-' + pad(now.getDate()) + ' 周' + WEEKDAYS[now.getDay()]
    )
    setPart('mode', document.documentElement.classList.contains('dark') ? 'DARK' : 'LIGHT')
    if (!clockTimer) clockTimer = setInterval(syncClock, 1000)
  }

  /* 幂等：已插就不重复插；不该存在就摘干净（否则 50-dock.css 的规则一旦不匹配，
   * 文字会以无样式纯文本露在侧栏里）。
   * 1.10.10 的侧栏是 aside[data-observation-sidebar]（flex 纵向，桌面端只有一套）；
   * 面板插在工具区（footer[data-observation-tools]）之前，也就是侧栏最底部；
   * 认不出工具区就整块插到侧栏末尾。 */
  function syncDock() {
    var sidebars = document.querySelectorAll('aside[data-observation-sidebar="true"]')
    Array.prototype.forEach.call(sidebars, function (sidebar) {
      var existing = sidebar.querySelector(':scope > .' + DOCK_CLASS)
      if (!active() || !dockEnabled()) {
        if (existing) existing.remove()
        return
      }
      if (!existing) {
        var tools = sidebar.querySelector(':scope > footer[data-observation-tools]')
        var dock = buildDock()
        if (tools) sidebar.insertBefore(dock, tools)
        else sidebar.appendChild(dock)
      }
    })
    syncClock()
  }

  /* ---------------------------------------------------------------- 启动 */

  var scheduled = false

  function schedule() {
    if (scheduled) return
    scheduled = true
    setTimeout(function () {
      scheduled = false
      if (document.hidden) return
      apply()
      ensureCard()
      syncDock()
    }, 180)
  }

  function start() {
    apply()
    watchNativeCardClicks()
    ensureCard()
    syncDock()
    if (active()) syncServerStyle(false)
    /* 宿主是 React 应用，路由切换会重建 DOM，卡片要能自己长回来 */
    new MutationObserver(schedule).observe(document.body, { childList: true, subtree: true })
    window.addEventListener('hashchange', schedule)
    window.addEventListener('popstate', schedule)
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start)
  } else {
    start()
  }

  /* 调试入口：控制台里 __loneTrail.enable(true) 可强制开关 */
  window.__loneTrail = {
    get active() {
      return active()
    },
    enable: function (value) {
      setActive(!!value)
      if (active()) syncServerStyle(true)
    },
  }
})()
