---
title: Docs and Hygiene Review
type: reference
visibility: public
owning-repo: .github
status: active
last-verified: 2026-10-14
---

# Docs & Hygiene Review — Exeris Systems (L2 step, ADR-085 §J.33)

## Trigger
Every pull request in any Exeris repository, as **Step 1b of `pr-review.md`** — after the cross-repo impact check, before the repo-specific review. Runs on the substance the L1 gates cannot judge. Do not repeat what CI already reported; read the CI step summary first and reference it.

**One exception, and it is not a policy: a pull request that modifies THE WORKFLOW FILE THIS RUN ENTERED THROUGH, or a workflow of the same repository that file calls through `uses: ./.github/workflows/…`, is never reviewed by this routine.** The runner action refuses to start on one — *"the workflow file must exist and have identical content to the version on the repository's default branch"*, and *"a reusable workflow in this repository that the workflow calls … must exist on the repository's default branch with identical content"* — which is its own supply-chain guard and nothing a caller can configure away. A workflow called from another repository, or one the entry does not call, is outside that guard: a pull request changing one is reviewed like any other, and this routine has nothing to say against it.

How loudly it fails depends on the caller. Where publication is off — `publish` defaults to `false`, which is every repository but this one — the job still reports success, so the absence of a review looks exactly like a clean one and the only tell is a model step that lasted four seconds. Where it is on, the publish step finds no verdict and the required check goes red with a comment saying so, which is the fail-closed path working: the review is still missing, but nobody mistakes it for a passing one. A change to CI reaches `main` carrying its L1 gates and nothing from this layer either way. Where that bites is a caller repository editing its own `guardrails.yml`, and `exeris-systems/.github` editing any workflow its own `guardrails.yml` calls. A person closes it by reviewing the change themselves and applying `human-reviewed`: the publication records who looked and at which commit, takes the label off, and greens the check on the strength of that record. The record is scoped and it ages — it counts only for the commit it names, so the next push leaves it behind and the check is red again.

**`human-reviewed` outranks this routine's verdict, and it does so everywhere, not only here.** The routine is an instrument; a person reading the diff is not, and a layer whose verdict outranks the person it reports to has stopped being a review. It used to decide nothing outside this exception, which had that backwards.

One condition, and it is not a limit on the person. Where a **BLOCKED** verdict stands against the same commit, the label greens it only once that person has said something on the pull request *after* the block — not approval, which the label already is, but an account: what the block got wrong, or what was done about it. A label event carries no text, so the text is a comment, and *after* is what makes it an answer rather than something written before there was anything to answer. The record quotes it. That a block is overridable at all is the cost, stated rather than hidden; what keeps it from being a bypass is that the record names the person, names the commit, quotes their account, and the next push leaves it behind.

**A pull request does not write the rules it is judged by, and is not judged on files it cannot show.** This routine is fetched from the organisation repository's default branch, so a change to it takes effect on the next review rather than its own. A repository's own extension is read at the pull request's base commit for the same reason: an extension is an ordinary file in the reviewed tree, and a rule added on a branch was measured being cited by the verdict on that branch — the direction that matters is the reverse, where a rule removed on a branch stops applying to it. The cost is the one the routine already pays: a pull request that changes the rules is reviewed under the old ones.

The reverse case is the checkout showing less than the branch. The runner reads its own configuration from the checkout — `.claude/**`, `CLAUDE.md` and the other paths it names — so it restores those from the base branch whatever the pull request does to them, and keeps what the pull request wrote under `.claude-pr/`, never executed. Content at the restored path is not the change, and a finding about it describes the checkout. The changed paths among them are handed over per run in `restored-paths.txt` rather than left as a rule to remember, and the change is judged from the copy under `.claude-pr/`.

**A pull request opened by a bot is not reviewed, and it is not green either.** Those were one word, `draft-or-bot`, and one answer. Only the draft half earns it: GitHub refuses to merge a draft whatever this check says, so the colour decides nothing. A pull request an App opened *can* be merged, so greening it is a merge gate reporting a pass on a change nothing read — and ADR-087 §B.8 never granted that, naming a passing verdict and the path-filter skip and calling every other state red. The colour now comes from the standing verdict, which for a first pull request is red because none exists. Not spending a model on a dependency bump is a decision about cost and it stands; claiming a pass for one was never part of it.

**Both labels are checked for who applied them, and the check is GitHub's own field.** `needs-review` starts a review and `human-reviewed` tells the required check a person made one; both are ordinary labels, so every App installed on the organisation holds `pull-requests: write` and can apply either. Applying them *is* the capability, and a routine able to grant itself that capability is not a gate. The publication therefore reads `sender.type` from the event: a `Bot` applying `human-reviewed` records no review, has the label taken off, and gets a refusal written in its place naming it — the colour stays whatever the standing verdict already said, because a bot touching a label is not evidence about the change in either direction. A `Bot` triggering the readiness path does not start a review at all. What this cannot see is a **machine user** — an ordinary account a script holds a token for reports `User` exactly like a person, and telling those apart needs a list of people this does not have. The door it closes is the one an App walks through, which is the one that is open.

## Inputs
- The PR body (template per `pr-conventions.md`) and the squash-commit subject.
- The diff, restricted to: `docs/**`, `*.md`, `CLAUDE.md`, `.github/**`, `CHANGELOG.md`, `MIGRATION*.md`, `adr-index.md`, Java files whose diff touches `/** … */` blocks — and, for the `code` part, the source, script, workflow and build files its heading names.
- The standards: `exeris-docs/standards/*.md`. Cite rule numbers in findings (`docs-style-guide.md rule 5`).
- **Not judged: `.agents/vendor/**`.** It is a bundle vendored whole at a pinned digest and never edited in place, so a finding about its content cannot be fixed in the pull request that carries it; it belongs to the bundle's own repository. That the tree, the pin and the digest agree is `docs-lint`'s agent check. The plan counts a vendored file for no part.
- **Judged through their source: generated copies.** A file whose header says `DO NOT EDIT. Generated from <source>` is a renderer's output, and nobody authors it. A finding about its text is a finding about the source: where the source is in the diff it belongs there, and where the source is not — a bundle's file, another repository's — nothing is reported about the copy's content. `generated-paths.txt` names these per run. Whether a copy still matches its source is `docs-lint`'s adapter check, which also catches a copy edited by hand; under `src/app/generated/**` that edit is rule 20f's as well.

## Parts

The steps are grouped into six parts. A part names the files it applies to and judges nothing
else: where the diff has none of them, the part finds nothing and says nothing. The `pr` part is the
exception, because its subject is the pull request itself, and it applies to every pull request
whatever it changes. Each rule keeps its number wherever it sits, so a finding cites
`docs-guardrails-review.md#<n>` whichever part raised it. Two parts may apply to one file — an ADR
is a page under `docs` and a record under `records`, a Java file has comments under `code-docs` and
behaviour under `code` — and each judges it by its own rules. A repository's own extension, when it
passes one, is a seventh part, `repo`, described under `## Repository extension`; like `pr`, it
applies to every pull request of that repository.

## Part `pr` — the pull request, its commits and its compatibility claim (every pull request)

Standards: pr-conventions.md, commit-conventions.md, changelog-conventions.md.

Body:

1. Does *Motivation* name a constraint, failure or measurement? "Improve", "clean up", "align" without a cause → `[STYLE]`.
2. Does *Result* say what is **not** covered? Absent → `[STYLE]`.
3. Does the *Classification* block match the diff? A `docs-only` scope class with Java changes, `Wall impact: none` with a new cross-module import, `Compatibility impact: none` with a japicmp-reported change → `[HARD BLOCK]` (the classification is what routes review; a wrong one is worse than none).
4. Do the *Verification* commands prove the claim (tagged tests for kernel changes, `-Pparanoid` for off-heap, `javadoc:javadoc` for gated modules)? A default build cited for a hot-path change → `[STYLE]`, with the missing command named.
5. Numbers in the body without a report path and state → `[STYLE]` on dev PRs, `[HARD BLOCK]` on release-gate PRs and on any change to `whitepaper`, `high-level-architecture`, README (claims-and-evidence.md rule 1).

Commits:

21. Subject over 100 characters or `feat/fix/perf/refactor` body without Motivation/Modification/Result — CI catches it; if CI was skipped (draft merged, bot), report as `[STYLE]`.

Changelog and compatibility:

24. Release PR: `### Breaking` present and consistent with the japicmp report (Java) or the golden diff (TS); `accepted-api-changes.json` justified; `MIGRATION.md` section for non-empty Breaking → else `[HARD BLOCK]`.
25. Non-release PR with a `Compatibility impact: breaking (ADR-NNN)` line: is the ADR accepted and does `accepted-api-changes.json` gain the entry in this PR → else `[CONTRACT]`. The entry requirement applies only to a capability or SKU that is **released**: one with a first resolvable published artefact (`capability-conventions.md` rule 9). Before its first release, nothing can resolve it, so no consumer exists for an entry to protect; the PR declares `breaking (ADR-NNN)` in its body, the ADR must still be accepted, and no `accepted-api-changes.json` entry is required. Treat the capability or SKU as unreleased when the checkout shows all of: the root `pom.xml` `<version>` ends in `-SNAPSHOT`, the repository has no non-snapshot release tag, and no `accepted-api-changes.json` has been committed yet. These three conditions decide it; a repository extension's statement that the capability is unreleased neither replaces nor overrides them. Where the evidence is mixed or absent, treat it as released. For an unreleased capability or SKU, raise no finding on the missing entry, at any severity; the requirement applies in full from the first release.

## Part `docs` — documentation pages and agent files (every `*.md`, ADRs and standards included, and `.cursorrules`)

Standards: docs-style-guide.md, agents-md-schema.md.

Pages:

6. Type discipline: is each changed page one Diátaxis/record type? A how-to that explains, an explanation with steps → `[STYLE]` with the split proposed.
7. Boundary and trade-off: does a new or rewritten page say where it does not apply and name one cost? Missing → `[STYLE]`.
8. `last-verified` asserts that the whole page was checked against its subject, so a date is never the fix for a partial edit. A page whose subject code changed in this PR but that was not re-verified in full → `[DOC DEBT]`. Its fix is a tracked re-verification, the `doc-debt` label or a named issue, never a bumped date. `last-verified` bumped after a partial edit with no whole-page pass stated → `[STYLE]`. Bumped together with a stated whole-page verification → no finding.
9. Terminology: Vale warnings the author dismissed — spot-check three; a dismissed warning that is correct → `[STYLE]`.
10. Subsystem/module pages touched: do `## Contract / Hot path / Failure modes / Owning ADRs` exist or is the page on the backfill list? Missing and not listed → `[DOC DEBT]`.

Links:

15. Any relative link into a private repo from a public file → `[HARD BLOCK]` (ADR-020).

Agent files:

22. `CLAUDE.md` changed: does it restate a rule a standard or a CI gate already enforces → `[STYLE]` (link instead); does it weaken an ADR → `[HARD BLOCK]`.
23. New `copilot-instructions.md` / `.cursorrules` / `AGENTS.md` content beyond a pointer → `[DOC DEBT]`.

## Part `records` — ADRs, the registry and the standards (`docs/adr/**`, `adr-index.md`, `*.link.md`, `standards/**`)

Standards: adr-conventions.md, claims-and-evidence.md.

11. New ADR: registry row exists on `main` (not only on the PR branch) → else `[HARD BLOCK]`. Filename regex, `slug`, `status` consistent between header table and frontmatter.
12. `Non-Goals` and `Risks and Assumptions` present and non-trivial ("Reversed by:" names evidence) → else `[STYLE]`.
13. Amended ADR: `## Amendments` entry dated, original text preserved, registry status `upd.` → else `[HARD BLOCK]` (silent rewrite of an accepted decision).
14. Cross-repo ADR: stubs present or listed as pending in the same PR → else `[CROSS-REPO]`.
14a. A performance, footprint, throughput or cost figure inside an ADR or a `standards/` page → `[HARD BLOCK]` (`claims-and-evidence.md` rule 6, ADR-085 §G.26a). The figure is usually a real measurement; the page is the fault, so the fix is to cite the report rather than to defend the number. Two things are not this and are not findings: a threshold in a `Reversed by:` clause, which states what evidence would overturn the decision rather than a property of the system, and a figure in an RFC or a Research document, which is what those are for. Read before this rule existed, ADR-088 carried five such figures past four review rounds — each one caught under some other rule, one per round, because none of them was wrong about sourcing.

## Part `code-docs` — doc comments, comments in code and API goldens (`*.java`, `*.ts`, `*.py`, `*.yml`, `*.yaml`, `*.sh`, `api/**`, `src/tools/**`, generated output)

Standards: javadoc-conventions.md, tsdoc-conventions.md, comment-conventions.md.

Javadoc:

16. First sentence states the contract, not the name → else `[STYLE]`.
17. SPI type touching buffers/memory/threads without the three contract lines → `[CONTRACT]`.
18. `@implSpec` used for caller guidance or `@apiNote` for implementer requirements (swapped) → `[STYLE]`.
19. `@throws` on a method that can raise an `ExerisKernelException` without the EX-code → `[CONTRACT]`.
20. `<pre>{@code` examples added → `[STYLE]` (use `{@snippet}`).

20a. **A comment narrates history — in any language, and not only a doc comment.** "previously returned", "used to be", "fixed in 0.8.1", PR/issue numbers, why an earlier design was wrong → `[STYLE]` with the CHANGELOG/ADR destination named. Three gates catch the anchored list, all reading the same `comment-history.json`: Checkstyle over Java, ESLint over TypeScript, `comment_history_check.py` over Python, YAML and shell. This step catches what no token list can — "no longer" and a bare "used to" in a past-tense reading, and the comment that is true today yet exists only to explain a diff. `comment-conventions.md` is the rule; a comment that needs a story is a missing ADR link.

TypeScript doc comments and goldens:

20b. Javadoc markup in a `.ts` doc comment (`<p>`, `{@code}`, `@author`, `{type}` in a tag, `@param name desc` without the hyphen) → `[STYLE]`.
20c. Export added to a published package without a release tag (`@public/@beta/@alpha/@internal`) → `[CONTRACT]`.
20d. `api/*.api.md` or `api/tools.api.json` changed: a `-` line (removed tool/export/`required` input) with *Compatibility impact* `none` → `[HARD BLOCK]`; an added line with `none` → `[STYLE]` (should say `additive`). Golden changed without the `api-surface` label → `[STYLE]`.
20e. Tool `description` string in `src/tools/**` changed → treat as 20d: it is the public documentation the model reads, and the golden diff must show it.
20f. Emitter header string changed, or a new emitter with its own header text instead of the shared helper → `[CATEGORY-B]`; a file under `src/app/generated/**` edited without a generator run in the same PR → `[CATEGORY-B]`.

## Part `code` — what the changed code does (source, scripts, workflows and build files: `*.java`, `*.kt`, `*.ts`, `*.tsx`, `*.js`, `*.mjs`, `*.py`, `*.sh`, `*.yml`, `*.yaml`, `pom.xml`, `package.json`, Gradle build files; not generated output)

What every repository's code owes, whatever its own rules add. A repository's invariants — its boundaries, its hot path, its memory model, its modes — are its `repo` part; this part is the review its `repo-routine` would otherwise have to restate. It judges behaviour, not what the comments say about it (`code-docs`), and not whether the body describes the diff (`pr`). Formatting, naming and idiom are the linters' and are not findings here.

A finding here names the line and the input, state or sequence that makes it true, traced through the callers the checkout has. A defect you cannot reach from anything in the repository is a question, and it goes in `suggestions`, not in `findings`.

26. **Correctness.** The change is wrong on an input or path it makes reachable: an unhandled edge case, an error path that swallows the failure or leaks what it acquired, a contract its callers rely on broken, a merge artefact (a duplicated block, an orphaned branch, a conflict marker) → `[HARD BLOCK]`.
27. **Published surface.** A public type, method, annotation, configuration key, CLI flag, workflow input or wire format removed, renamed, narrowed, or given new behaviour under its old name, with no deprecation path — the old form kept and marked for a release — and no `breaking (ADR-NNN)` in the body → `[CONTRACT]`.
28. **Build and publication.** A build-file change that alters what consumers receive — a module entering or leaving the published set, a dependency's scope or version reaching them, a plugin or profile a gate depends on disabled, publication metadata removed — and that the body does not name → `[CONTRACT]`. A build that cannot succeed as written (a module that does not exist, a property nothing defines) → `[HARD BLOCK]`.
29. **Risk.** A secret written into code, a log or an artefact; untrusted input reaching a shell, a query or a path unescaped; a workflow that runs pull-request content with secrets or write scope → `[HARD BLOCK]`. Shared mutable state touched without the guard its neighbours use, or a blocking call or per-call allocation added on a path the repository names hot → `[CONTRACT]`.
30. **A change in behaviour has a test that fails without it.** None, or one that cannot fail on the defect it names — it asserts nothing the change affects, or it passes against the code before the change → `[CONTRACT]`. A change that alters no behaviour needs none, and saying so is enough.

## Part `security` — what the change does to an attacker's position (the caller's `security-paths`, or the files `code` names less test sources; opt-in)

Runs only as a run of its own, where the repository sets `security-review: true`; the whole routine does not include it. It judges the **diff**: what this change opens, widens or stops checking. Rule 29 stays with `code`, and a finding it already states is not repeated here.

Start from the assumption that this change introduces a vulnerability, and look for where. A review that sets out to confirm the change finds what its author already checked. Then try to refute what you found: look for the guard in the caller, the configuration default and the sibling class, because a finding whose guard exists is a false one.

A finding states four things: the input or event an outsider controls; the path from it to the line, through callers the checkout has; the guard that is absent; and the impact. It cites the code as path and symbol. Where one of the four is missing it goes in `suggestions`, said as a question, and never in `findings`. State the scenario in words and stop there: no working exploit, payload or reproduction recipe. The comment is public on a public repository, and the fix does not need one.

A weakness that was there before this pull request and that it does not make worse is not a finding, and on a public repository it is not published in any form, `suggestions` included: write in `suggestions` only that a matter outside this diff needs a private report under `SECURITY.md`, with no location and no description.

Give each finding the severity below. Whether that severity decides anything is the caller's `security-blocking`, and the composition applies it; a run does not soften a finding because the part is advisory. The checklist behind the rules is the OWASP Code Review Guide and the OWASP ASVS 5.0 chapter each rule names.

31. **Trust boundary** (ASVS V2, V4, V6, V8). The change lets data from outside — a request, a frame, a header, a token, a stored record, a broker message — decide something before it is validated, skips an authentication or authorisation step on a path that had one, or turns a failure to decide into a permit → `[HARD BLOCK]`.
32. **Isolation** (ASVS V8, V14). State, a connection, a buffer or a context that belongs to one tenant, request or session can be read or written under another: a scope not bound, a pooled resource returned without its reset, a cache key without the owner → `[HARD BLOCK]`.
33. **Resource limits** (ASVS V2, V15). An outsider can make the change allocate, queue, wait or retry without a bound, or a configured limit stops applying on one of the paths it names → `[CONTRACT]`; `[HARD BLOCK]` where no authentication stands before it.
34. **Lengths and native memory** (ASVS V1, V15). A length, offset or count from outside is narrowed, added or multiplied without a range check; native memory is used after its owner released it, released twice, or not released on an error path → `[HARD BLOCK]`.
35. **Credentials and cryptography** (ASVS V9, V11, V12, V16). A certificate, signature, hostname, algorithm or expiry check removed or made optional by default; a non-cryptographic random source for a secret; a secret or a token reaching a log, an event or an error message → `[HARD BLOCK]`.
36. **Supply chain** (ASVS V13, V15). An action or a download no longer pinned to a digest, a permission or a secret handed to a job that did not have it, a release step that trusts what an unprivileged run wrote → `[CONTRACT]`.

## Repository extension
A calling repository may add to this routine. It may not subtract from it. Two optional inputs carry the extension, and a repository that passes neither gets this routine and nothing else.

- **`repo-routine`** names a file in the calling repository, handed to you as `REPOSITORY EXTENSION`. Read it and the policies it names, and apply it **after** the steps above. It may add checks, raise a severity this routine assigns, or forbid something this routine permits. It may **not** lower a severity, skip a step, or change the output format, the severity tags or the verdict schema below. Those belong to this file: a review whose shape varies by repository is one no shared check can be gated on, and the point of the extension is to stop repositories keeping a whole review workflow of their own to get their rules applied.
- **`repo-checks`** is a command CI runs in the checked-out repository before you, its combined output and exit code left in the file named as `REPOSITORY CHECK OUTPUT`. **You do not run it.** This runner's harness denies `Bash`, and a routine that asks for what the harness refuses produces a review reporting its own checks as `not-run` — measured, and the reason the command moved into CI. Read the file, judge what it found, and list each script in `checks_run` with what it reported. A non-zero exit is evidence, not a verdict: most repo-local scripts locate candidates rather than decide, so report what was found and let the finding carry the severity, rather than failing the review on an exit code.

Where the extension and this routine disagree about severity, the higher one stands. A condition under which a rule does not apply, such as the unreleased case in rule 25, is part of that rule in this file; an extension cannot add such an exemption, nor widen one, and a fact an extension states does not stand in for the conditions the rule names.

## Output format

```
DOCS & HYGIENE — <repo> — <PR title>

[HARD BLOCK] <file>:<line> — <standard> rule <n>: <finding> → <fix>
[CONTRACT]   …
[CROSS-REPO] …
[DOC DEBT]   <file> — <what is missing>; tracked as: <issue or backlog entry>
[STYLE]      …

CI already reported: <one line per L1 gate result — do not restate>
SUMMARY: <verdict — PASS | CONDITIONAL | BLOCKED>
```

`[DOC DEBT]` is a sibling of `[TCK DEBT]`: it never blocks a dev PR on its own, always names a concrete backlog item, and is counted and aged by the monthly `docs-guardrails-audit.md`. A PR is never approved with a `[HARD BLOCK]` finding.

## Verdict

The review also emits one JSON object valid against the composed verdict schema this repository ships, [`.agents/schemas/verdict.schema.json`](.agents/schemas/verdict.schema.json). `docs-review.yml` checks this repository out into `.guardrails/`, so at run time inside a caller that file is `.guardrails/.agents/schemas/verdict.schema.json`; only when `.github` reviews itself is it the path the link names. Read it from the checkout of *this* repository either way — a caller's own `.agents/schemas/verdict.schema.json` is that repository's schema, narrowed to that repository's roles, and is a different contract that does not know this routine's role or its `tag`.

Write the object to `verdict.json` in the root of the checkout under review, and repeat it as a fenced `json` block at the end of the review you write. The file is what the publication step reads, and the block is a fallback (ADR-087 §B.10). Both are consumed today: the split of Engineering Protocol 2 has landed, and a third source sits between them — the runner's own execution log, which is where the verdict actually arrives from, because this runner's harness denies the `Write` call the file needs and the comment needs a write scope the produce job does not hold. Write the object anyway: a runner that can write a file is the case §B.10 prefers, and the log is the one that works now.

`SUMMARY` above is `decision`, and the three words are the same three words, so nothing maps. `PASS with DOC DEBT` was never a third state: a `[DOC DEBT]` finding does not block on its own, so that run is `PASS` with a finding tagged `DOC DEBT`, and the label the publication step applies carries the rest. `CONDITIONAL` is for findings that have to be addressed before the merge and do not, on their own, refuse it.

A run that judges one part sets `part` to that part's name; the whole routine sets none. The verdict the publication reads for a review in parts is composed from the parts' verdicts and carries `parts`, what each part came to — that is `review_aggregate.py`'s to write, never a run's.

Each line above is one finding, and every part of the line has one field. The bracketed severity is `tag`; `<file>:<line>` is `location`, one string — the finding has no `file` or `line` field, and the schema refuses one; `<finding>` is `what`; `<standard> rule <n>` is `why`, as `<file>#<rule>` and nothing else; `→ <fix>` is `fix`, which every finding carries, a `[DOC DEBT]` included. A finding that refuses the merge carries `"blocking": true` — every `[HARD BLOCK]` does — and a `BLOCKED` verdict carries at least one such finding.

A tag is one per finding, not one per verdict: a run reporting a `[HARD BLOCK]` and a `[DOC DEBT]` writes two findings carrying two tags, not one severity for the verdict. `agent` is `exeris-org-reviewer`, the role that runs this routine rather than this file. `checks_run` names every L1 gate this routine was to read, the ones that had not reported included. Three of them are **mandatory** — `docs-lint`, `commit-lint` and `pr-body-check` — and a verdict that reports any of the three as `not-run` leaves the required check red whatever its `decision` says: a review resting on a gate nobody performed has not been performed either (ADR-087 §B.8). `javadoc-gate` and `tsdoc-gate` are not in that set, because a repository without a gated module runs neither, and a caller whose own gates must also be mandatory names them in `docs-review.yml`'s `mandatory-gates` input.

Two things the publication step deliberately does not do with `checks_run`, written here because they are decisions rather than omissions. A gate reported `fail` does not by itself make the required check red: §B.8 names the absent and the unrun, and a gate that ran and failed is already red in its own right, on the same pull request, where its author will look. But a `PASS` resting on one is a review disagreeing with a gate without saying so, and that is a `[CONTRACT]` finding for a human, not a state this step infers. And the labels the step compares against are the pull request's as of the moment the job was triggered, not the moment it writes: with `always()` and a queued concurrency group those can be minutes apart, so a label a human added in between is not seen, and none is removed that the map does not own. A finding in the prose and not in `findings`, or the reverse, is two reviews rather than one.
