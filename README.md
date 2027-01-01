# Proof Engine Showcase

**You are here · Showcase 4.0**

Build a page that a new reader can use without a tutor.

[Research 2.0](https://github.com/crabsatellite/proof-engine-research) · [Infrastructure 1.0](https://github.com/crabsatellite/proof-engine-infrastructure) · [Understanding 3.0](https://github.com/crabsatellite/proof-engine-understanding) · **Showcase 4.0**

[Start here](#try-an-exhibit) · [First project](https://github.com/crabsatellite/proof-engine-research/blob/main/skills/proof-engine-research/references/first-project.md) · [Resume existing work](https://github.com/crabsatellite/proof-engine-research/blob/main/skills/proof-engine-research/references/entry-points.md)

## How the tools fit together

Bring a result and its source directly to Showcase, or continue from a completed Understanding session. Ask a new reader to try the idea. Revise the first step they cannot follow and take any new questions back to Research.

```mermaid
flowchart TD
    T(["I have a topic"]) --> R["Research 2.0<br/>Propose a new question"]
    Q(["I have a question"]) --> W["Work on the question"]
    O(["I want an open problem"]) --> R2["Research 2.0<br/>Search public problems"]
    R --> W
    R2 --> W
    W --> D["Research 2.0<br/>Develop a solution"]
    W --> I["Infrastructure 1.0<br/>Check a claim or proof"]
    D -. "Optional" .-> I
    D --> E["Result and evidence"]
    E --> P["Review the manuscript and challenge its claims"]
    P -->|"Repair a gap"| D
    P -->|"Complete written argument"| V["Reviewed preprint"]
    P -->|"Verify exact statements"| K["Matching Lean proof and receipt"]
    I --> E
    B(["I already have a result"]) --> E
    K -->|"Verified draft and proof"| U["Understanding 3.0<br/>Explain and apply it"]
    E -->|"Result with a source"| S["Showcase 4.0<br/>Teach a new reader"]
    U -->|"Proof gap"| D
    U -->|"Try again"| U
    U --> S
    S --> A(["A reader tries the idea"])
    A -->|"Revise"| S
    A -->|"New question"| W
    A -->|"New topic"| R
    classDef here fill:#115e59,stroke:#2dd4bf,stroke-width:3px,color:#ffffff
    class S here
```

Research can propose questions, find public problems or develop solutions. The highlighted box shows where this repository fits.

## Try a mathematical exhibit

[Explore the Benzel tilings](https://crabresearch.com/benzel) in English or Chinese. Browse seven tilings of one board and 33 of another. Each has a single exceptional tile. Remove a step from the reconstructed argument and see what still follows.

The [source and evidence](https://github.com/crabsatellite/proof-engine-infrastructure/blob/v2.6.2/docs/benzel.md) distinguish the recorded checks from the teaching diagram. This illustration was built with Infrastructure. For a Showcase project, apply the exhibit review and evidence rules below.

## Try an exhibit

“Make an interactive page for a reader who can count and add. Start from these notes and let them discover why the identity works.”

The assistant checks the source, chooses and tests examples, writes the page, runs browser checks, and arranges mathematical review and independent reading. You choose the audience and what the exhibit should cover, and authorize hosting or sharing when requested. The AI explains a proof detail where the reader first needs it. Open the underlying review records, hashes or workflow when they answer a question about the page or the user asks to audit it.

## Setup for the assistant

Clone [this repository](https://github.com/crabsatellite/proof-engine-showcase) or download its source. From the repository root, create a project environment with `python -m venv .venv` and use its Python and CLI executables.

Use Python 3.11 or newer. In an isolated environment, run from this checkout:

```sh
python -m pip install .
proof-engine-showcase --version
proof-engine-showcase install-skill --skills-dir .agents/skills
proof-engine-showcase freeze examples/odd-sums/exhibit.json
proof-engine-showcase build examples/odd-sums/exhibit.json dist-example --draft
```

The command above installs into the current Codex project. When working in another project, use its `.agents/skills` directory explicitly. An existing Skill is checked before replacement. Other assistants can read the bundled [SKILL.md](src/proof_engine_showcase/proof-engine-showcase/SKILL.md) directly. A supplied wheel also includes the Skill.

Open `dist-example/index.html` in a browser. The example runs offline. The draft export means the page is ready to inspect.

## Review the actual page

For a general audience, choose a result or bounded part they can inspect. A counterexample page shows both why the object is allowed and where the claim fails. Keep the full result and sources available when the page covers only a part. Ask a fresh reader to start from the intended background and stop at the first gap they cannot justify. Repair that exact point. Use a new reader to read the revised page without the earlier explanation. Ask them to explain the result, apply it to a new example, and identify its scope. A separate mathematical reviewer checks the claim and its source. Record whether each reader is human or simulated.

Use the [technical reference](#technical-reference) to build an export bound to the actual three review records. The CLI checks the record structure and version binding. Actual reviewers assess the mathematics and reading. An existing [Understanding](https://github.com/crabsatellite/proof-engine-understanding) session can supply material, and Showcase can also start directly from a source with an explicitly bounded result. For the first-project route, start after the reader has demonstrated understanding.
Extract the idea with the reader, retain the exact draft and Lean proof versions,
and keep the resulting page linked to the claims, assumptions and supporting evidence.

## First-project handoff

For this route, install [Understanding 1.1 or later](https://github.com/crabsatellite/proof-engine-understanding) in the same environment. Standalone exhibits need only Showcase.

Build the exhibit after the first-project reader has completed the verified
Understanding session. Add `first_project_session` to the exhibit manifest with
the project's relative session record path. For `freeze` and `build`, pass
`--understanding-project <project>` and, when needed, `--understanding-key <key>`
from the same local environment. The checker re-verifies the completion receipt
and binds its digest to the exhibit. Ask the mathematical reviewer to confirm
that the exhibit's scope matches the result and explanation it inherits.
The exported page stores only the allowlisted website files.

## Technical reference

<details>
<summary>Manifest, review records, and browser checks</summary>

### Prepare a result page

Create a directory with `index.html`, its distributable assets, and a manifest like [the example](examples/odd-sums/exhibit.json). Write the exact statement and evidence boundary in the manifest and page. The source can be a URL to a frozen paper or archive or an anchor pointing to a complete self-contained argument on the page. Use an opaque preparer identifier. The `assets` array is the explicit distribution list. Omit review notes, workspaces, and private material from it and review the content of every selected file.

Run `freeze` on the manifest. The printed digest binds the declared claim, source, scope, and exact file bytes. Use the [review procedure](src/proof_engine_showcase/proof-engine-showcase/SKILL.md) on the draft exported from those files.

### Check delivery

Save the actual review reports in a local JSON list. Each entry has a `role`, the `digest` from `freeze`, its own `actor`, a `verdict`, and an `evidence` object. Use `pass` only for a completed review.

| Role | Evidence strings | Additional field |
| --- | --- | --- |
| `cold-reader` | `retelling`, `application`, `boundary` | `reader_type` is `human` or `simulated` |
| `mathematical` | `statement_check`, `reasoning_check`, `source_check` | Record which source version and evidence the reviewer actually checked |
| `browser` | `environment`, `interaction_check`, `keyboard_check`, `layout_check` | Name the browser and viewport sizes used |

The preparer, cold reader, and mathematical reviewer must use distinct actor identifiers. Keep failures and revision history in private working notes. Collect new reports for a revised digest. Distinct IDs and matching evidence records are structural checks. A person or reviewing agent still has to perform and judge the reasoning and reading.

```sh
proof-engine-showcase build path/to/exhibit.json reviewed-site --reviews path/to/reviews.local.json
```

The output directory must be new. The build copies only the manifest's assets. The manifest and review notes stay outside the site unless independently authored as public assets. It returns the reviewed digest and the reader type without collecting reader data or hosting the page.

### Run checks

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
```

To exercise the example in Chromium, install the optional test dependency and browser, then run the browser probe against the generated page.

```sh
python -m pip install playwright
python -m playwright install chromium
python tests/check_example.py dist-example/index.html
```

</details>

## Research and citation

Cite the result shown in the exhibit and give its source version. To report how the page was tested, also describe the task the reader tried and where the explanation changed.

[The Proof Engine Programme](https://doi.org/10.2139/ssrn.7433118) describes the research goals. [Explore all four tools](https://crabresearch.com/research/proof-engine) to choose a starting point.

For this software, cite [Proof Engine Showcase v0.2.0](https://github.com/crabsatellite/proof-engine-showcase/releases/tag/v0.2.0). The number 4.0 identifies this activity within Proof Engine. The tag identifies the source code.
