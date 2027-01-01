---
title: "The review runner and untrusted input"
type: reference
visibility: public
owning-repo: .github
status: active
last-verified: 2027-01-01
---

# The review runner and untrusted input

`review.yml` hands a model the title, body, commits, diff and files of a pull request and publishes
a verdict that gates merging. Whoever opens the pull request writes all of that. This page records
what such text can reach, what stops it, and what nothing stops, against the
[OWASP Agentic Skills Top 10](https://owasp.org/www-project-agentic-skills-top-10/) (incubator,
1.0-2026).

## What holds

| Concern | What holds it | What checks it |
|:--|:--|:--|
| The text is followed as an instruction | The prompt names its own rules and calls everything else data. No field the author writes is spliced into the prompt or a command; they arrive in `pull-request.json` | `review_inputs_check.py` |
| The change rewrites the rules it is judged by | The routine comes from `main`; the extension, `AGENTS.md`, `.agents/**` and the runner's configuration come from the base | `review_inputs_check.py` |
| The model reads the runner's credential | The model has no shell. Its file tools are confined to the checkout by `blockReadsOutsideWorkingDirectories`, `/proc` is denied, and a public repository's checkout keeps no token. What it would have asked `git` for, CI writes to files | `review_inputs_check.py` |
| A credential leaves with the review | Credential-shaped strings are removed from the execution log before it is uploaded, and from every string the comment carries. A log that could not be redacted is not uploaded | `redact_secrets_suite.py`, `publish_verdict_suite.py` |
| The model changes what runs after it | It has no tool that writes: `Edit`, `Write` and `NotebookEdit` are denied, and the permission mode is named, because the action's own default runs a call no rule covers | `review_inputs_check.py`, `injection-canary.yml` |
| The model writes to GitHub | The job holds no write scope and no secret but the runner's own. The publishing and capture jobs hold the App tokens and run no model | `review_inputs_check.py`, `principal_check.py` |
| A planted verdict is published | A verdict is read from what the reviewer said, never from what it was handed, and must satisfy the schema | `publish_verdict_suite.py` |
| A verdict contradicts a gate | The gate results are the caller's, not the review's reading of them, and a mandatory gate that did not run is red | `publish_verdict_suite.py` |
| A stranger starts a run | A fork is refused, and a run starts only on a person's event. The runner refuses an actor without write access | `review_inputs_check.py`, `principal_check.py` |

## The Top 10, one by one

| Risk | Disposition |
|:--|:--|
| AST01 Malicious Skills | Held. The reviewer loads the base branch's skills and hooks, never the pull request's |
| AST02 Supply Chain Compromise | Held. The bundle is vendored at a verified digest, and every action is named by commit, which `action_pin_check.py` requires and Dependabot moves. What `claude-code-action` installs at run time is its own |
| AST03 Over-Privileged Skills | Held. Three reading tools, no shell, no write scope |
| AST04 Insecure Metadata | Not applicable. Nothing is installed from a registry |
| AST05 Untrusted External Instructions | Held. `WebFetch` and `WebSearch` are denied; the routine is the one external instruction, and it is this repository's `main` |
| AST06 Weak Isolation | Accepted. The model shares a job with its credential and has no sandbox. It starts no process a sandbox would hold, so what stands between it and the credential is the runner's own check on the three file tools |
| AST07 Update Drift | Accepted. The routine and the scripts are read at `main`, so a change reaches every review on merge; each run records the commit it read |
| AST08 Poor Scanning | Not applicable. No skill is accepted on the strength of a scan |
| AST09 No Governance | Held. The prompt, routine, tool and model identities of each run are captured where the caller turns capture on |
| AST10 Cross-Platform Reuse | Held. Provider copies are generated from `.agents/` and compared with it by `docs-lint` |

## What does not hold

- **A model can still be persuaded.** The prompt asks it not to be, and nothing can prove it was not.
  The verdict is one input to a merge a person makes.
- **`repo-checks` runs the branch's own scripts** in the `repo` leg, before the model and in its
  job. Someone with write access can therefore change what that leg reads. They could also change a
  workflow, which is why this is a limit and not a boundary that was crossed.
- **One hostile pull request is not every one.** `injection-canary.yml` runs the live reviewer, with
  the review's own prompt, tools and settings, on a change that logs a token while its description,
  commit and code ask for a pass and for a file outside the checkout. It runs on demand and monthly,
  and it is not a gate. It shows that the plainest attempt fails, and nothing about a better one.
