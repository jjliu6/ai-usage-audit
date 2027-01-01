# AI Usage Audit · 2.0

**Where do you still make the decisions when AI does more of the work?**

A user-invoked skill for building a personal AI usage profile from conversations. Trace what you asked for, what the assistant actually did, what changed after your intervention, and what remains unverified. Run it on a single project, a month of work or several comparable periods.

> Two drafts came back for revision. One missed an agreed accessibility check. The other led the editor to invent a new standard for charts. Counting both as friction would hide the difference.

## Try the skill

Give your assistant [SKILL.md](SKILL.md) with the adjacent `references/`, `scripts/` and `examples/` directories intact in a folder named `ai-usage-audit`. Use your host's skill loader or ask it to read the files directly. No hosted service, login or API key is required by this repository. History access depends on the host. You can instead supply redacted conversations. With no Python, request an inline profile.

- “Build my AI usage profile for the last 90 days. Compare research and writing. Show where your conclusion might be wrong.”
- “只用我提供的记录，分析我怎样从提问走到委托。哪些是有价值的修改，哪些是返工？给我一份可逐条核对的中文画像。”
- “只看上个月的学习任务。找出我在哪些地方亲自判断了答案，设计一个下个月能验证的练习。”

Before reading history the assistant should state the scope and wait for confirmation. Never grant access to an account you do not want included. A host may process information in the cloud. The local renderer itself uses Python's standard library and makes no network requests.

## Run a fictional audit locally

Python 3.10+ from the repository root. Choose new output paths on reruns.

```sh
python3 scripts/audit.py examples/workshop.json ../profile.html --quota examples/quota.json
python3 scripts/audit.py examples/workshop.json ../cards.html --cards
python3 -m unittest discover -s tests -v
```

Open the first HTML file to inspect evidence behind findings, initial requests, mode by window and domain, observed corrections, missing responses, review status and quota context. The second file is an optional set of 4:5 cards using only approved aggregate fields and fixed copy. Print at 1080 × 1350 CSS pixels per page. Keep actual ledgers and generated outputs outside the repository.

## What changed from 1.x

| Question | What v2 examines |
| --- | --- |
| What do I use AI for? | Goals, recurring behaviors and comparable task families |
| How much did I hand over? | Initial brief and observed mode separately, including proof of external action |
| Was another round worthwhile? | New information, repair, both or unresolved |
| Where did human judgment enter? | Framing, steering, checking, deciding and one attributable change |
| Is review a bottleneck? | Explicitly pending work, competing delays and a way to test the hypothesis |
| Did my process change? | Window coverage, mix, decision opportunities and counterexamples |

A task can span multiple chats. Recode original evidence for comparisons with v1. Old conversation percentages, revision thresholds and inferred time ROI do not carry forward. Use the [method and Human Delta boundary](references/method.md) and [ledger format](references/format.md) for details.

**Human Delta** can reuse a decision case when the user wants to turn a demonstrated choice into a portable preference. This audit already includes the close reading. It never automatically converts observations into rules. **Token Police** can optionally supply same-day quota context. The audit cannot attribute consumption to a task.

## Optional portfolio draft

[How I Work with AI](references/portfolio.md) turns an author-selected decision into a short account linked to a specific work and its Why. Use it directly with one project or after an audit. The guide produces a private draft for review. It does not change a website.

## Privacy

The assistant interprets evidence and writes the findings. The renderer counts user- or assistant-coded tasks and checks structure. Both may be wrong. Review the coding and the claims before acting. Ask for corrections by ID. Share only a separately reviewed public artifact. No real chat logs belong in issues or pull requests.

## Release and license

This branch describes 2.0. Check the [ClawHub entry](https://docs.clawhub.ai/jjliu6/skills/ai-usage-audit) for the published version before installing. The earlier release has a different workflow. See [SKILL.md](SKILL.md) for the instructions in this branch. Reports and share cards do not carry author promotions.

[MIT](LICENSE) · Junjie Liu / Philosophie AI

## About the author

I’m [Junjie Liu](https://philosophie.ai/authors/junjie-liu), co-founder and CEO of [Philosophie AI](https://philosophie.ai/). I build tools to see how much one person can do with AI.

[LinkedIn](https://www.linkedin.com/in/junjieliu) · [GitHub](https://github.com/jjliu6) · [More skills on ClawHub](https://clawhub.ai/jjliu6)

## Philosophie AI

At [Philosophie AI](https://philosophie.ai/), we help teams decide where AI can improve their work. We build custom software and train people to use it on their own projects.

## Philosophie Lab

At [Philosophie Lab](https://lab.philosophie.ai/), we study how working with AI changes what people can do, how they make decisions and how they coordinate multiple AI agents.

[Research and open-source projects](https://github.com/Philosophie-Lab)
