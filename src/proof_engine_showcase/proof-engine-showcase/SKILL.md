---
name: proof-engine-showcase
description: Build a standalone web exhibit for a mathematical result, then revise it at the first point a fresh reader cannot follow. Use for a result page with a route from elementary examples to the precise claim and its evidence.
---

# Proof Engine Showcase

Deliver a page a stranger can use without a live tutor. The user supplies the
result, intended audience and publication decision. You verify the sources,
build the page, test it, and obtain reviews. Describe the result and open
limitation before internal record formats. Introduce mathematical details where
a reader needs them. Show Skill mechanics when the user asks to reproduce or
audit the work. Start from the supplied result or paper. Reuse suitable interactive material and public result pages. A prior Understanding session is optional.

An existing bounded result with an inspectable source can enter Showcase
directly. Establish the audience's actual or intended starting knowledge.
Use familiar ideas directly and introduce any unfamiliar concept before relying
on it.

For a first-project handoff, ask the reader who demonstrated understanding to
identify the central idea another person should be able to reuse. Use their
actual contribution, preserve the proof and manuscript versions, and link the
page to the exact result and evidence. Add `first_project_session` to
the exhibit manifest and pass the actual project with `--understanding-project`
to the freeze and build commands. The first-project handoff is ready only
while its Understanding completion receipt is current.

## Set the target

Read the actual source. Identify its version, author, exact claim, hypotheses, proof idea, scope and evidence locator. If the request covers a whole result, one example or lemma is an intermediate delivery. Mark conjectures, prior work and illustrative calculations at the point where readers might mistake them for the result.

Record the intended reader's starting skills. Start with the smallest concrete instance of the paper's actual objects. Work up to the precise claim, introducing each symbol, operation and inference when the next step needs it. Offer short prerequisite branches where useful. Let experts jump to the statement and source. When the complete result is
too hard for the intended audience, offer a smaller supported statement or
counterexample with an inspectable test. Show every hypothesis the witness
satisfies and which conclusion fails. Link the fuller result, and state the
page's narrower claim or teaching scope.

## Build the exhibit

Use an interaction when a prediction or visible change makes a step easier to understand. Follow examples with the reasoning for the full stated scope. Make the page self-contained for its intended audience, give evidence and attribution, and exercise its actual controls, boundary values, keyboard operation, narrow-screen layout and source links. Compare computed exhibits with original data or an independent calculation.

If the `proof-engine-showcase` CLI is available, use the example manifest and review fields documented with the package. Run `freeze` and `build --draft` for the version to be read. Keep private preparation and reader records outside the site. Without the CLI, record the exact hashes of the manifest and each distributed file yourself.

## Read cold, repair, read cold again

Use a fresh reviewer context. Give it only the rendered page, the reader's starting skills, and a neutral task. Keep prior reviews, source notes, and explanations out of this context. A simulated child identifies itself as a simulated reader.

Have the reviewer work from the start. At the first place they cannot justify the next step, record the exact text or control, their attempted reasoning, and the missing idea. Fix the page where that idea becomes necessary. If the stop reveals a flaw in the result or its source, suspend the affected claim until the source is resolved.

Give the revised page to another fresh reader, starting from the beginning. Ask for an unaided retelling, a previously unseen small application and the claim's boundary before providing answers. A separate source-aware reviewer checks the statement, reasoning, examples and evidence. Keep iterating on concrete gaps. If independent review is unavailable, deliver with the outstanding review identified.

## Deliver the reviewed version

Bind the actual reader, mathematical, and browser reports to the exact exhibit version. Record reader type, starting skills, first stop, revision and what the fresh reader demonstrated. Use `build --reviews` with the actual current reports when the CLI is available. Do not invent reports, actor IDs, or a pass. An agent simulation supplies evidence about the readability of this page for the simulated starting point. A claim about actual children requires evidence from actual readers. Hosting and sharing use the user's authorized destination.
