# -*- coding: utf-8 -*-
"""跑两组演示样例并生成终端风格 HTML 报告（供截图）。

输出：reports/report-good.html、reports/report-broken.html
报告内容为本地样例校验结果，不含绝对路径、凭证或真实业务信息。
"""
import html
import json
import os

from validate import validate

HERE = os.path.dirname(os.path.abspath(__file__))
REPORTS = os.path.join(HERE, "reports")
os.makedirs(REPORTS, exist_ok=True)

CASES = [
    ("good", "合规样例 · 全部通过", "good"),
    ("broken", "问题样例 · 出包拦截", "broken"),
]

CSS = """
body { margin:0; background:#0d1117; font-family:'Consolas','Cascadia Code',
 'Microsoft YaHei',monospace; color:#e6edf3; padding:28px; }
.term { background:#161b22; border:1px solid #30363d; border-radius:12px;
 max-width:920px; overflow:hidden; }
.bar { display:flex; align-items:center; gap:8px; padding:12px 16px;
 border-bottom:1px solid #30363d; color:#8b949e; font-size:14px; }
.dot { width:10px; height:10px; border-radius:50%; }
.body { padding:18px 20px; font-size:14px; line-height:1.9; }
.title { font-size:17px; font-weight:700; color:#e6edf3; margin-bottom:10px; }
.row { display:flex; gap:10px; }
.tag { min-width:52px; font-weight:700; }
.ok { color:#3fb950; }
.fail { color:#f85149; }
.detail { color:#8b949e; }
.sum { margin-top:12px; padding-top:10px; border-top:1px solid #30363d; }
.badge { display:inline-block; padding:2px 10px; border-radius:6px; font-size:13px; }
.b-pass { background:#1f6f3a; color:#3fb950; }
.b-fail { background:#8a2424; color:#f85149; }
"""

PAGE = """<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head>
<body><div class="term">
<div class="bar"><span class="dot" style="background:#f85149"></span>
<span class="dot" style="background:#d29922"></span><span class="dot" style="background:#3fb950"></span>
<span>delivery-validator · 离线静态校验（演示样例）</span></div>
<div class="body">
<div class="title">{title}</div>
{rows}
<div class="sum">{summary}</div>
</div></div></body></html>"""


def render(case_key: str, title: str, manifest_name: str) -> str:
    root = os.path.join(HERE, "samples", case_key)
    with open(os.path.join(HERE, "manifests", manifest_name + ".json"), encoding="utf-8") as f:
        manifest = json.load(f)
    report = validate(root, manifest)

    rows = []
    for c in report["checks"]:
        cls = "ok" if c["status"] == "OK" else "fail"
        tag = "OK  " if c["status"] == "OK" else "FAIL"
        rows.append(
            f'<div class="row"><span class="tag {cls}">[{tag}]</span>'
            f'<span>{html.escape(c["label"])}</span>'
            f'<span class="detail">—— {html.escape(c["detail"])}</span></div>'
        )
    s = report["summary"]
    green = s["allGreen"]
    badge = f'<span class="badge {"b-pass" if green else "b-fail"}">{"全部通过（全绿）" if green else "未全绿 · 存在拦截项"}</span>'
    summary = (f'合计：{s["total"]} 项 &nbsp;|&nbsp; PASS {s["pass"]} &nbsp;|&nbsp; '
               f'FAIL {s["fail"]} &nbsp;&nbsp; {badge}')
    return PAGE.format(css=CSS, title=title, rows="\n".join(rows), summary=summary)


def main() -> None:
    for key, title, m in CASES:
        page = render(key, title, m)
        out = os.path.join(REPORTS, f"report-{key}.html")
        with open(out, "w", encoding="utf-8") as f:
            f.write(page)
        print("written:", out)


if __name__ == "__main__":
    main()
