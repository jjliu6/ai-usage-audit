"""Render either the private audit or an isolated set of aggregate cards."""
import argparse
import json
from collections import Counter
from html import escape
from pathlib import Path

from metrics import (CHOICES, MODES, STAGES, classified, corrections, quota_days,
                     require, validate)


def e(value):
    return escape(str(value), quote=True)


def table(headers, rows):
    head = "".join(f'<th>{e(h)}</th>' for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{e(v)}</td>" for v in row) + "</tr>"
                   for row in rows)
    return ('<div class="scroll" tabindex="0"><table><thead><tr>' + head +
            '</tr></thead><tbody>' + body + '</tbody></table></div>')


def page(lang, title, body, css):
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>{e(title)}</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#f3f2ed;color:#102f30;
font:16px/1.65 system-ui,sans-serif;overflow-wrap:anywhere}}
h1,h2,h3,p{{margin:0 0 .7em}}h1,h2{{letter-spacing:-.04em;line-height:1.22}}
small,.label{{font:700 12px/1.5 monospace;letter-spacing:.09em}}
@media print{{*{{print-color-adjust:exact;-webkit-print-color-adjust:exact}}}}
{css}</style></head><body>{body}</body></html>"""


REPORT = """
main{max-width:1100px;margin:auto;padding:40px 5% 80px}
header{border-top:5px solid;padding:18px 0 0}
h1{font-size:clamp(34px,6vw,64px);margin:24px 0}
h2{font-size:26px;margin-top:44px}h3{font-size:20px}
article,.box{background:#fff;padding:clamp(14px,3vw,32px);margin:16px 0;border-radius:12px}
article{border-left:5px solid #ce582f}article p:last-child{margin:0}
a,.label,b{color:#9a4021}a{display:inline-block;padding:3px 9px;background:#faf0e9;margin:3px}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:2px}
.stats div{padding:20px;background:#123e40;color:#f3f2ed}
strong{display:block;font-size:34px;line-height:1.25;font-weight:600}
.scroll{overflow:auto;background:white;margin:12px 0 18px}
table{border-collapse:collapse;width:100%;text-align:left;font-size:14px;font-variant-numeric:tabular-nums}
th,td{padding:10px 14px;border-bottom:1px solid #e1e6df;white-space:nowrap}
th{background:#e1eae5}summary{cursor:pointer;font-weight:650}
details{border-bottom:1px solid #c6d3cb;padding:14px 0}details:target{background:#fff4da}
details p{margin:8px 0}footer{margin-top:42px;border-top:1px solid;padding-top:12px}
@media print{main{padding:0}article,tr,details{break-inside:avoid}th,td{white-space:normal;padding:4px}
.scroll{overflow:visible}table{font-size:10px}h2{break-after:avoid}}
"""


def private_report(data, quota=None):
    zh = data['language'] == 'zh'
    def t(cn, en):
        return cn if zh else en

    rows = data['tasks']
    known = classified(rows)
    counts = Counter(r['mode'] for r in rows)
    title = t("我的 AI 使用画像", "My AI usage profile")
    out = ['<main><header><small>AI USAGE AUDIT　 /　 02　 ·　 PRIVATE</small>',
           f'<h1>{title}</h1><p>{e(data["scope"])}</p></header>']
    add = out.append
    stats = [(len(rows), t("独立任务", "Distinct tasks")),
             (len(known), t("模式已知", "Classified")),
             (counts["?"], t("模式未知", "Unknown mode")),
             (sum(r["review"] == "pending" for r in rows), t("明确待验收", "Explicitly pending"))]
    add('<div class="stats">' + ''.join(f'<div><strong>{n}</strong>{s}</div>' for n, s in stats) + '</div>')
    add(f'<div class="box"><span class="label">{data["sample"].upper()} · {e(data["timezone"])}</span>'
        f'<br>{e(data["coverage"])}</div>')
    cases = len(known) < 10 or data["sample"] == "convenience"
    if cases:
        add(t("仅作个案阅读。样本小或选择性强，不估算总体比例。",
              "Case reading only. Small or selected sample. No population estimates."))
    add('<h2>' + t("从证据到下一步", "From evidence to a test") + '</h2>')
    anchors = {r["id"]: i for i, r in enumerate(rows)}
    if not data["findings"]:
        add(t("尚无可支持的结论。可从下方编码表补充证据。", "No supported findings yet. Inspect the ledger below."))
    for i, finding in enumerate(data["findings"], 1):
        links = ' '.join(f'<a href="#r{anchors[k]}">{e(k)}</a>' for k in finding["ids"])
        add(f'<article><small>0{i}　 /　 {links}</small><h3>{e(finding["observation"])}</h3>')
        for field, label in (("alternative", t("另一种解释", "Alternative")),
                             ("test", t("下一次试验", "Next experiment"))):
            add(f'<p><b>{label}</b>　{e(finding[field])}</p>')
        add('</article>')

    add('<h2>' + t("从委托到执行", "From request to observed work") + '</h2>')
    add(t("L1 问答　L2 共创　L3 交付　L4 有凭据的外部操作　? 未知。每个任务只计一次。",
          "L1 inquiry · L2 co-creation · L3 deliverable · L4 verified external action · ? unknown. One count per task."))
    def distribution(group, values):
        grid = []
        for name in values:
            part = [r for r in rows if r[group] == name]
            c = Counter(r["mode"] for r in part)
            if part or group == "window":
                grid.append([name, len(part), *[c[m] for m in MODES], c["?"]])
        return grid
    for key, label, values in (("window", t("抽样窗", "Window"), data["windows"]),
                               ("brief", t("初始委托", "Initial brief"), CHOICES["brief"]),
                               ("domain", t("任务领域", "Domain"), dict.fromkeys(r["domain"] for r in rows))):
        add(table([label, "N", *MODES, "?"], distribution(key, values)))
    add(t("N = 0 表示没有观察记录。窗口可能长短不一。初始委托按提问、共创、交付、执行分别编码为 ask、co、delegate、act。",
          "N = 0 means no observations. Windows may differ in length. Initial brief records the request before any revisions."))

    add('<h2>' + t("每个阶段，AI 承担了什么？", "The mix of work over time") + '</h2>')
    palette = ["#b7cfc8", "#55a69e", "#124e50", "#c45532", "#d6d3ca"]
    add('<p>' + "　".join(f'<span style="color:{color}">■</span> {m}'
                         for m, color in zip((*MODES, "?"), palette)) + '</p>')
    for window in data["windows"]:
        part = [r for r in rows if r["window"] == window]
        if not part:
            continue
        c = Counter(r["mode"] for r in part)
        add(f'<div>{e(window)} · n={len(part)}</div><div style="display:flex;margin:5px 0 14px" aria-hidden="true">')
        for m, color in zip((*MODES, "?"), palette):
            add(f'<span style="background:{color};width:{c[m]/len(part):.4%};height:20px"></span>')
        add('</div>')
    add('<p>' + t("每条包含模式未知的任务，长度归一化。原始数量见上表。",
                   "Each bar includes unknown modes and spans its entire window sample. See counts above.") + '</p>')

    add('<h2>' + t("人在哪一步介入？", "Where did the human intervene?") + '</h2>')
    add(t("同一任务可出现多个阶段。只统计可见行为，零次记录不代表人没参与。",
          "Stages can overlap. Zero recorded events cannot establish absence."))
    group_rows = []
    for m in (*MODES, "?"):
        subset = [r for r in rows if r["mode"] == m]
        if not subset:
            continue
        yes, observed, missing = corrections(subset)
        ratio = f"{yes}/{observed}" if observed else "—"
        if not cases and observed >= 10:
            ratio += f" ({yes / observed:.0%})"
        bounds = f"{yes}/{len(subset)} – {yes + missing}/{len(subset)}" if missing else "—"
        group_rows.append([m, *[sum(s in r["stages"] for r in subset) for s in STAGES],
                           ratio, missing, bounds])
    add(table(t(["模式","定标准","引导","核查","决断","纠正/可判","未知","缺失上下界"],
                ["Mode","Frame","Steer","Check","Decide","Corrected/known","Unknown","Bounds"]),
              group_rows))
    add(t("纠正只看有后续证据的任务。上下界分别假设未知项全部未纠正或全部纠正。各组任务难度、暴露机会可能不同。",
          "Corrections use known responses only. Bounds assign every unknown first to no, then to yes. Risk and opportunities for review may differ."))
    # Check overlap before drawing a contrast between the endpoint groups.
    ends = [r for r in rows if r["mode"] in ("L1", "L4")]
    if {r["mode"] for r in ends} == {"L1", "L4"}:
        add('<h2>' + t("问答与执行，有多少可以直接比较？", "Do inquiry and action overlap?") + '</h2>')
        strata = {}
        for r in ends:
            groups = strata.setdefault((r["domain"], r["window"]), {"L1": [], "L4": []})
            groups[r["mode"]].append(r)
        comparable = []
        for key, groups in strata.items():
            left, right = (corrections(group) for group in groups.values())
            if left[1] and right[1]:
                comparable.append([*key, f"{left[0]}/{left[1]}", f"{right[0]}/{right[1]}",
                                   left[2], right[2]])
        if comparable:
            add(table(t(["领域", "时间窗", "L1 纠正/可判", "L4 纠正/可判", "L1 未知", "L4 未知"],
                        ["Domain", "Window", "L1 yes/known", "L4 yes/known", "L1 unknown", "L4 unknown"]),
                      comparable))
            add(t("只显示两组都有可判记录的领域与时间窗。任务难度仍可能不同。",
                  "Only cells with observable responses in both groups appear. Difficulty can still differ."))
        else:
            add(t("同一领域、同一时间窗内，没有同时包含可判问答和执行反馈的样本。无法分离任务类型和协作模式的影响。",
                  "No domain and window has observable responses in both groups. Task mix and collaboration mode cannot be separated here."))

    def tally(key, words):
        c = Counter(r[key] for r in rows)
        return "　·　".join(f"{label} {c[val]}" for val, label in zip(CHOICES[key], words))
    for key, label, cn in (("iteration","迭代",["推进","修复","兼有","无","未知"]),
                           ("review","验收",["接受","退回","待验收","不适用","未知"]),
                           ("outcome","结果",["已核验","仅陈述","失败","未知"])):
        add(f'<p><b>{t(label,key.title())}</b>　{tally(key, t(cn, CHOICES[key]))}</p>')
    if quota is not None:
        add('<h2>Token Police</h2>')
        add(t("仅按同日并列。下降以百分点计，不同额度不可相加，不能归因到任务。缺测未知。",
              "Same-day context only. Decreases in percentage points. No cross-quota totals or task attribution. Gaps are unknown."))
        if quota:
            add(table(t(["日期","工具","额度","确认下降","未确认","读数","当日任务"],
                        ["Date","Agent","Limit","Confirmed","Unconfirmed","Readings","Tasks that day"]), quota))
        else:
            add(t("没有日期重合。", "No dates overlap."))
    add('<h2>' + t("逐项核对", "Review the coding ledger") + '</h2>')
    add(t("点击展开每条记录。用编号提出更正，修订原始编码后重新生成。", "Expand a record. Correct its ID in the ledger and regenerate."))
    for i, r in enumerate(rows):
        add(f'<details id="r{i}"><summary>{e(r["id"])}　{r["mode"]}　{e(r["domain"])}　{e(r["window"])}</summary>')
        add(f'<p>{e(r.get("date") or "?")}　{e(r["evidence"])}</p>')
        for key in ("receipt","response","queue","delta"):
            if r.get(key):
                add(f'<p><b>{key}</b>　{e(r[key])}</p>')
        add('<p>' + ' · '.join(f'{k} = {e(r[k])}' for k in CHOICES) + '</p>')
        add('<p>' + e(", ".join(r["stages"])) + '　/　' + e(", ".join(r["agents"])) + '</p></details>')
    add('<footer>' + t("私人报告，含任务线索。请勿直接转发。", "Private task evidence. Review before sharing.") + '</footer></main>')
    return page(data["language"], title, ''.join(out), REPORT)

CARDS = """
body{background:#d8dfdc}
main{width:min(96vw,74vh,1080px);margin:2vh auto;container-type:inline-size}
section{position:relative;aspect-ratio:4/5;background:#fffaf0;color:#123e40;margin-bottom:3vh;
padding:7cqw;display:flex;flex-direction:column;justify-content:space-between;gap:2cqw}
section:nth-child(even){background:#123e40;color:#fffaf0}
header,footer{border-top:.24cqw solid;padding-top:2cqw;font:600 2.35cqw/1.45 system-ui}
h1{font-size:8.6cqw;line-height:1.12;margin:0;max-width:96%;text-wrap:balance}
big{display:block;font:550 16cqw/1.02 system-ui;letter-spacing:-.065em;color:#bb4724}
section:nth-child(even) big{color:#ffc69d}
p{font-size:3.7cqw;line-height:1.4;margin:0}
i{display:block;background:#b3c9be;height:2cqw;margin-top:3cqw}
i span{display:block;background:#cd592c;height:100%}
@page{size:1080px 1350px;margin:0}
@media print{main{width:1080px;margin:0}section{margin:0;break-after:page}section:last-child{break-after:auto}}
"""


def share_cards(data):
    # Entirely separate output. No raw content, arbitrary labels, task IDs or metadata.
    def t(cn, en):
        return cn if data["language"] == "zh" else en

    rows = classified(data["tasks"])
    total = len(rows)
    require(total >= 10 and data["sample"] != "convenience",
            "Cards need at least ten classified tasks and a defined sampling design")
    cards = [(t("我的 AI 协作画像", "How I work with AI"), str(total),
              t("个可分类任务。沿着一次次委托，看我在哪些地方把决定留给自己。",
                "classified tasks. I looked for the points where I kept a decision in my hands."), None)]
    acted = sum(r["mode"] == "L4" for r in rows)
    checked = sum("check" in r["stages"] for r in rows)
    for n, title, body in (
        (acted, t("哪些任务走到了执行？", "When did AI take action?"),
         t("有外部操作凭据。交付一份草稿和直接修改共享系统，承担的风险可能不同。",
           "had evidence of an external action. Delivering a draft and changing a shared system can carry different risks.")),
        (checked, t("我在哪些任务里核查过？", "When did I check the work?"),
         t("能看到我核查的痕迹。没留下痕迹的任务，也可能在线下完成了检查。",
           "showed a human check. A review outside the conversation may leave no trace here."))):
        if min(n, total - n) >= 5:
            cards.append((title, f"{n}/{total}", body, n / total))
    cards.append((t("下次可以多记一件事", "One thing to record next time"),
                  t("为什么？", "Why?"),
                  t("每次接受或退回结果时，记下决定依据。下一次复盘，看看哪些标准值得提前写进委托。",
                    "Record the reason for accepting or returning the work. Which checks would be worth adding to the next brief?"), None))
    foot = t("个人样本 · 仅含可分类任务 · 不衡量能力或工时",
             "One person · Classified sample only · No skill or time estimates")
    out = ["<main>"]
    for i, (title, number, body, fraction) in enumerate(cards, 1):
        bar = f'<i><span style="width:{fraction:.2%}"></span></i>' if fraction else ''
        size = min(16, 104 / len(number))
        out.append(f'<section><header>AI USAGE AUDIT　 /　 {i:02} — {len(cards):02}</header>'
                   f'<h1>{title}</h1><div><big style="font-size:{size:g}cqw">{number}</big>{bar}</div>'
                   f'<p>{body}</p><footer>{foot}</footer></section>')
    return page(data["language"], "AI Usage Audit", "".join(out) + "</main>", CARDS)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ledger", type=Path)
    p.add_argument("output", type=Path)
    options = p.add_mutually_exclusive_group()
    options.add_argument("--cards", action="store_true")
    options.add_argument("--quota", type=Path)
    args = p.parse_args()
    try:
        data = validate(json.loads(args.ledger.read_text(encoding="utf-8")))
        quota = None
        if args.quota:
            quota = quota_days(data, json.loads(args.quota.read_text(encoding="utf-8")))
        html = share_cards(data) if args.cards else private_report(data, quota)
        require(args.output.suffix.lower() == ".html", "Use an .html output")
        with args.output.open("x", encoding="utf-8") as f:
            f.write(html)
    except (OSError, ValueError, TypeError, AttributeError, KeyError, OverflowError) as error:
        p.error(str(error))


if __name__ == "__main__":
    main()
