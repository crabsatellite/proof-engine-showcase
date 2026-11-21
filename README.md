# Proof Engine Showcase

Proof Engine 4.0 turns a mathematical result into a standalone web exhibit. A visitor can start with a concrete example, reach the precise claim, and inspect the reasoning and its source. Software version **0.1.0**.

## Install and try the example

With Python 3.11 or newer, run from the repository root.

```sh
python -m pip install .
proof-engine-showcase install-skill
proof-engine-showcase freeze examples/odd-sums/exhibit.json
proof-engine-showcase build examples/odd-sums/exhibit.json dist-example --draft
```

Open `dist-example/index.html` in a browser. The example runs offline. A local wheel works in place of `.` in the install command. The installer uses the Codex skills directory and accepts `--skills-dir` for a different location. The bundled skill is also available at [SKILL.md](src/proof_engine_showcase/proof-engine-showcase/SKILL.md).

## Prepare a result page

Create a directory with `index.html`, its distributable assets, and a manifest like [the example](examples/odd-sums/exhibit.json). Write the exact statement and evidence boundary in the manifest and page. The source can be a URL to a frozen paper or archive or an anchor pointing to a complete self-contained argument on the page. Use an opaque preparer identifier. The `assets` array is the explicit distribution list. Omit review notes, workspaces, and private material from it and review the content of every selected file.

Run `freeze` on the manifest. The printed digest binds the declared claim, source, scope, and exact file bytes. Use the [review procedure](src/proof_engine_showcase/proof-engine-showcase/SKILL.md) on the draft exported from those files.

## Check delivery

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

## Run checks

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
