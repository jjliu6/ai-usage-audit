# How to read a collaboration

An audit describes behavior in an observed sample. A person might ask questions in one tool, delegate builds in another and approve work offline. A change in the first tool's mix can coexist with no change in the person's work. Report the narrowest claim the evidence sustains.

## Sampling and units

1. Write down the question, local dates, time zone, source × window grid, excluded projects and unit before retrieval. Prefer a census of authorized material. If capped, divide the range into calendar periods, sort eligible IDs by time and use a prespecified systematic sample (e.g. every fifth with a recorded start). Track visible, retrieved, sampled and unreadable conversation counts in each cell. If the host returns relevance-ranked snippets only, call this a convenience sample and use cases. Never infer a population rate from it.
2. A **task** is a goal with its own acceptance decision. One chat can include two tasks. Five agents debating one release can be one task. Require a shared artifact, explicit handoff or verifiable common decision before joining. Mark uncertain duplicates aside and give a sensitivity note. Split an independent new goal, keep revisions of the same goal together. Count each task once, in the window of its first observed request. Mark left/right censoring. A new project run can extend an audit only after consent, with the same codebook, deduplication and an explicit source grid.
3. Keep an intake ledger. Explain every gap from conversations to tasks (exclusions, merges and splits). Within the task ledger, retain unknown mode rows. A missing month is a gap. Never turn it into zero. Predeclare comparable windows. For disproportionately sampled windows show each separately. Pooled counts describe the sample only. To estimate a population share requires known inclusion probabilities and a design accounting for clusters. The bundled renderer does not do this.
4. Evidence priority depends on the question. User turns show intent and judgment. Pairs of revisions show a change. A file diff, tool result or receipt shows an action. A test shows only what it tested. A user's acceptance shows acceptance, not downstream success. A model saying “done”, a title or an installation list proves none of these. Retain a private locator such as T07/u3→a4, never a secret or transcript. Label retrospective self-reports. Use secondary accounts only as hypotheses.

## Codebook v2

Record the **first substantive brief** separately from the highest *observed* collaboration mode. This lets an initial question become an execution without erasing the trajectory. If studying whether delegation predicts later correction, use the initial brief and only corrections after it. The final-mode table is descriptive. A correction can itself prompt execution.

| Field | Codes and decision rule |
| --- | --- |
| brief | ask = explanation or critique, co = co-develop, delegate = bounded deliverable, act = authorization to change external state, ? = insufficient. A request to open a PR is act even if no tool runs. |
| mode | L1 explanation, lookup, critique or conceptual exploration. L2 substantive joint shaping through alternatives or criteria. L3 AI produces a complete delegated deliverable for review. L4 verified external action such as writing to a shared system. Use L4 > L3 > L2 > L1 only for overlap. This is an indexing convention, never a maturity scale. A plan to act or a failed call alone cannot establish L4. For an ambiguous boundary use ?. |
| stages | Multi-select frame (scope, constraints or success criteria), steer (mid-course direction), check (human inspects or challenges), decide (explicit disposition). Count a stage at most once per task. A person can frame and decide without correcting. An automated check alone is not a human check. |
| correction | yes = a visible human identifies an error, misfit or explicitly rejects an existing result. no = sufficient follow-up includes a response to the work with no correction in the observed sequence. ? = no observable response, truncated sequence or unclear attribution. A preference added after a correct draft, a request for more detail, an AI self-fix or an approval alone must not be counted as yes. Document the turn. |
| iteration | advance = new criterion, knowledge, decision or risk retired with a trace. repair = repeated work to restore an already agreed requirement. mixed = both. none = complete trace with no iteration. ? = unresolved. Give a before/after example. A repair may be valuable. Disagreement need not signal a defect. |
| review | accepted, rejected, pending (explicit queue or deferral), na (no review expected), ? (missing). Do not count silence as acceptance, rejection or backlog. A rejected draft followed by an accepted revision ends accepted with correction=yes. |
| outcome | verified = independent evidence of the scoped result, reported = attributed claim only, failed = observed failure against a criterion, ? = unknown. Distinguish a shipped change from its eventual benefit. |
| domain / agents | Use a stable domain vocabulary and pseudonymous actor roles. Record a second agent only if the record shows its work. Distinguish independent blind assessment, review with prior answer visible, relay, parallel production and reconciliation. A list of subscriptions is insufficient. |

### Calibrate against hard cases

| Trace | Coding rationale |
| --- | --- |
| User asks for an explanation, then authorizes a change. A tool confirms it. No subsequent human turn. | ask → L4, correction=?, review=?. Establishes a change, leaves review unobserved. |
| User commissions a complete draft, rejects a factual error, checks the fixed draft and accepts. | delegate → L3, yes, repair, accepted. No evidence yet of impact on readers. |
| Six rounds uncover a new assessment criterion and one previously specified constraint is restored. | mixed. Inspect the work product to choose L2 or L3. Six rounds alone settle neither. |
| Two reviewers repeat the same finding after reading one another. | One task, correlated reviews. Check whether the second found any new issue or changed the decision. |
| A learner asks the same question a week later in a deliberate recall exercise. | Learning practice. Test recall on a fresh problem before inferring retention or decline. |

Before drawing conclusions recode borderline cases without looking at the headline. On larger audits double-code a prespecified subset across windows, including negative cases. Record reviewer type, disagreement counts and decisions. A second pass by the same model is a consistency check, not independent validation. Invite correction by task ID. Recompute after dropping contested rows or changing plausible classifications and report if the headline flips.

## Eight questions for a deep profile

| Lens | Look for | Challenge the first explanation |
| --- | --- | --- |
| Intent and domain | Topic × goal, information, exploration, practice, decision, artifact or action. Compare to stated priorities. | One long investigation and ten quick lookups distort counts. No time estimates from counts. |
| Recurring behavior | Context restarts, recurring questions, revisited hypotheses, reusable artifacts. | Deliberate repetition, retrieval practice, new context and independent checking can all recur. |
| Delegation | Brief → mode transitions and stage participation. Compare the same task family. | Changed tool access or task risk can move the distribution. Higher mode does not mean greater autonomy. |
| Iteration | What changed between two versions? Separate advancement, repair and unresolved loops. | Check how much exposure there was to revision. More turns give more opportunities to observe an objection. |
| Judgment and learning | Where did the person set a criterion, explain a choice or demonstrate transfer? | No visible manual work gives no evidence of skill loss. Try an unaided parallel task and delayed recall. |
| Orchestration | Draw evidenced handoffs, who saw which answer, who reconciled differences, and which unique finding changed the disposition. | Multiple brands need not imply parallelism, independence or added value. |
| Resources and outcomes | Confirmed deliveries, explicit open reviews, waiting for a decision, comparable quota readings by product. | A queue needs outstanding work at a cutoff and its owner. Test a bottleneck with arrival and decision timestamps, repeated backlog snapshots and competing delays. Never infer attention, cost, hours or value from quota. |
| Change over time | Within comparable periods inspect mode, intervention and outcome together. Revisit a previous experiment. | Check domain mix, coverage, tools, product versions, project visibility and right censoring before describing a shift. |

### Quantify without manufacturing a trend

- Show counts behind every fraction. Mode share uses classified tasks only. Within each mode the visible correction fraction is yes / (yes + no). Display unknown separately. With no known responses show “unobserved”. For y yes, n no and u unknown, a sensitivity range over **all** these tasks runs from y/(y+n+u) to (y+u)/(y+n+u). This is a missingness bound, not a confidence interval. Compare groups under opposite extreme assignments.
- A four-group sequence of 1/6, 4/6, 2/6, 5/6 has an endpoint contrast and a middle reversal. Never call it a steady increase. Tiny groups should be described as cases. The renderer uses counts only for small groups. Numeric display cutoffs are editorial safeguards, not tests of significance.
- Check for reversals within domain, risk, period and review opportunity. If a high-action group mostly contains high-risk tasks, compare like with like first. If they do not overlap, say the contrast cannot be isolated. Do not confuse the number of corrections with their severity, review quality or contribution. Avoid causal language even when an association survives.
- A map of AI action × visible human involvement is useful only with explicit axes. Use verified external action versus other known modes, crossed with recorded framing/steering and checking/decision. Keep missing traces outside. An empty cell describes no observations. Avoid labels that imply value, effort or ability.
- For a change claim show the two windows, eligible bases, gap, changed access and at least one counterexample search. If only the mix changes, say that. Never pool quota percentages, infer a charge per conversation or attribute a daily decrease to a task. Compare same-day observations only in a shared time zone.

## How far should the audit go into Human Delta?

Use a **shared evidence record**, with two different outputs. The audit owns the pattern across work. It can answer “When did my judgment enter?” and include a close reading without requiring another product. Human Delta owns the optional decision record and its potential reuse. It asks “What choice changed this result, under which conditions would I repeat it?”

Example. A user rejects an attractive graph because its intervals differ, asks for dates, then accepts a corrected chart. Audit records one review, one correction and the final disposition. The decision record compares the two charts, attributes the comparability criterion and notes the remaining uncertainty about reader comprehension. Simply counting the rejection misses the criterion. If the AI proposed the change and the user clicked accept, do not credit the user with inventing it.

For each optional record capture task ID, proposal and proposer, criterion and author, human choice, observable delta, validation, plausible alternative and scope. No baseline means the counterfactual is unknown. One decision is a case. Two independent decisions supporting the same bounded prediction permit a hypothesis. Search for conflicting evidence. Only explicit approval of the principle or a direct standing instruction permits a portable rule. Never infer an endorsement from approval of the artifact. Export only requested, approved rules with exceptions. No automatic transfer of private rows or memory writes.

Keep this capability inside the audit for case reading. Consider consolidating the products only if a user can also start with one decision, inspect attribution, reject or narrow inferred rules, and reuse only endorsed material independently. Those operations have different consent and evidence requirements than counting interactions.

## End with an experiment

Use “in these tasks, when X, I observed Y, except Z”. Name the strongest rival explanation. Offer a reversible change, baseline, comparison group, observation period, benefit and guardrail. Example: alternate a three-line acceptance brief with the usual brief for ten comparable drafts. Track repairs per reviewed draft **and** missed errors on a blind check. Abandon the change if quality drops. Lower correction counts alone can mean less review.
