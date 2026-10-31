# -*- coding: utf-8 -*-
"""HTML helpers for the TIM Lab v2 rebuild."""

import html


def esc(src):
    return html.escape(src.strip("\n"))


def code_card(title, src, tag="C", source="", note=""):
    source_html = f'<span class="source-ref">{source}</span>' if source else ""
    note_html = f'<p class="code-caption">{note}</p>' if note else ""
    return f'''<div class="code-card">
  <div class="code-card-head">
    <span class="code-title"><span class="file-tag">{tag}</span>{title}</span>
    <button class="copy-button" type="button">复制代码</button>
  </div>
  <pre><code>{esc(src)}</code></pre>
  {source_html}{note_html}
</div>'''


def code_tabs(group, tabs, label="代码对照"):
    buttons = []
    panels = []
    for i, tab in enumerate(tabs):
        active = i == 0
        tabindex = "" if active else ' tabindex="-1"'
        buttons.append(
            f'<button class="tab{" active" if active else ""}" id="{tab["id"]}-tab" type="button" '
            f'role="tab" aria-selected="{str(active).lower()}" aria-controls="{tab["id"]}" '
            f'data-tab-target="{tab["id"]}"{tabindex}>{tab["label"]}</button>'
        )
        source = f'<p class="source-label">{tab["source"]}</p>' if tab.get("source") else ""
        note = f'<p class="code-note">{tab["note"]}</p>' if tab.get("note") else ""
        panels.append(
            f'<div class="tab-panel{" active" if active else ""}" id="{tab["id"]}" role="tabpanel" '
            f'aria-labelledby="{tab["id"]}-tab"{"" if active else " hidden"}>'
            f'{source}<pre><code>{esc(tab["src"])}</code></pre>{note}</div>'
        )
    return f'''<div class="code-comparison" data-tab-group="{group}">
  <div class="code-header">
    <div class="tab-list" role="tablist" aria-label="{label}">{''.join(buttons)}</div>
    <button class="copy-button" type="button">复制代码</button>
  </div>
  {''.join(panels)}
</div>'''


def section_head(no, kicker, title, lead):
    return f'''<div class="section-heading">
  <div class="chapter-number">{no}</div>
  <div><p class="eyebrow">{kicker}</p><h2>{title}</h2><p>{lead}</p></div>
</div>'''


def goal(text):
    return f'''<div class="section-goal">
  <span class="goal-mark">◎</span>
  <div><strong>本节目标</strong><p>{text}</p></div>
</div>'''


def key_cards(items):
    cards = []
    for i, (small, title, body) in enumerate(items, 1):
        cards.append(f'''<div class="key-card"><small>{small}</small><strong>{title}</strong><p>{body}</p></div>''')
    return f'<div class="key-grid">{"".join(cards)}</div>'


def callout(kind, mark, title, body):
    return f'''<div class="callout {kind}">
  <span class="callout-mark">{mark}</span>
  <div><strong>{title}</strong><p>{body}</p></div>
</div>'''


def table(headers, rows, cls="param-table"):
    head = "".join(f"<th>{h}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
    return f'''<div class="comparison-table-wrap">
  <table class="{cls}"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>
</div>'''


def mode_map(items):
    cards = []
    for mode, title, body, code in items:
        cards.append(f'''<div class="mode-item" data-mode="{mode}"><h3>{title}</h3><p>{body}</p><code>{code}</code></div>''')
    return f'<div class="mode-map">{"".join(cards)}</div>'


def verify(title, body):
    return f'''<div class="verify-box"><p class="mini-label">验证</p><strong>{title}</strong><p>{body}</p></div>'''


def formula(main, side):
    return f'''<div class="formula-panel"><div class="formula-main">{main}</div><div class="formula-side">{side}</div></div>'''


def practice(items):
    lis = []
    for i, (title, body) in enumerate(items, 1):
        lis.append(f'<li data-n="{i}"><strong>{title}</strong><p>{body}</p></li>')
    return f'<ol class="practice-list">{"".join(lis)}</ol>'
