<p align="center">
  <img src="assets/banner.svg" alt="LabelAxisGuard · Classification  /  Score axes" width="960">
</p>

<h1 align="center">LabelAxisGuard</h1>

<p align="center"><strong>Which class owns the largest score?</strong></p>

<p align="center"><img src="assets/badges.svg" alt="Python 3.10+ · Dependencies 0 · Version 0.2.1 · Ruff 0.17.8 · License 0BSD" width="632"></p>

<p align="center"><strong>English</strong> · <a href="README.zh-CN.md">简体中文</a> · <a href="examples/">Examples</a> · <a href="tests/">Tests</a></p>

[Quick start](#quick-start) · [Integration](#integration) · [Data contract](#data-contract) · [CLI reference](#cli-reference) · [Scope and limits](#scope-and-limits) · [Development and verification](#development-and-verification)

## Why LabelAxisGuard?

Sample `a` has scores `[0, 9, 1]`. Column 1 (zero-based) means `cat` to the model and `dog` to the evaluator. With exactly the same scores, the three-sample example moves from `1.0` accuracy to `0.0` under positional decoding.

- A checkpoint and a dataset enumerate classes in different orders.
- A tie is broken after sorting labels, changing the predicted class.
- Absent classes are silently assigned zero recall and distort a macro average.

![Sample a · the winning column stays in place](assets/concept.svg)

## Quick start

From the repository root, use Python 3.10+ · standard library only.

```bash
python -m pip install .
labelaxisguard examples/safe.json --summary
python -m labelaxisguard examples/safe.json --json
```

To exercise a deliberate failure directly from the checkout, run the next command. Exit `1` is expected. Omit `--summary` for the full JSON report.

```bash
python labelaxisguard.py examples/broken.json --summary
```

![Recorded CLI output and exit codes for LabelAxisGuard](assets/demo.svg)

[Passing report](examples/safe-report.json) · [Failing report](examples/broken-report.json) · [Original plot](assets/demo.png). Both controls use synthetic data.

## Integration

Find the first maximum in model order. Decode that same index once with `model_order` and once with `expected_order`. The reported permutation gathers columns into expected order. The pass condition compares the orders directly, even if both accuracies happen to match.

```python
import json
from pathlib import Path
from labelaxisguard import audit

bundle = json.loads(Path("examples/broken.json").read_text(encoding="utf-8"))
order = audit(bundle)["permutation_for_expected_order"]
scores = bundle["samples"][0]["scores"]
assert [scores[k] for k in order] == [9, 1, 0]
```

After installing the project in CI, add this step. Replace the control with your own input when auditing a real run.

```yaml
- name: Check LabelAxisGuard control
  run: python -m labelaxisguard examples/safe.json --summary
```

## Data contract

| Field | Contract |
|---|---|
| `expected_order, model_order` | Nonempty arrays of distinct nonempty labels, with identical label sets. |
| `samples` | Each item has a unique `id`, a known `truth` and one finite score per model label. |
| `tie_count, disagreements` | Count tied maxima and list rows where the two decodings disagree. |
| `semantic_confusion, index_assumed_confusion` | Sparse cells and per-class recall. Unobserved classes have null recall and are omitted from the macro average. |

First `disagreements` record from the failing report

```json
{
  "id": "a",
  "semantic": "cat",
  "index_assumed": "dog",
  "truth": "cat"
}
```

## CLI reference

| Argument | Behavior |
|---|---|
| `bundle` | UTF-8 JSON file up to 16,000,000 bytes. Rejects duplicate keys and nonfinite numbers. |
| `--summary` | Print a one-line verdict and counts. |
| `--json` | Print the full report. This is the default. |
| `--version` | Show the release version. |
| `-h, --help` | List options and usage. |

| Exit | Meaning |
|---|---|
| `0` | Control passed or the requested help or version was displayed. |
| `1` | A valid run produced findings. |
| `2` | Invalid arguments, data or input file. |

## Scope and limits

Label names must be authoritative. The audit cannot infer synonyms, recover missing classes, or evaluate calibration. If scores tie, retain the original model tie policy when remapping.

## Development and verification

Use a fresh environment and a clean `dist/` directory. [CI](.github/workflows/ci.yml) covers Python 3.11 and 3.12 on Linux, Windows and macOS.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python tools/check_release.py --install
python -m unittest discover -s tests -v
```

The [release check](tools/check_release.py) runs the installed command from a temporary directory. To regenerate the original plot separately, install `matplotlib` and run `python assets/render_demo.py`. This writes `demo.png` and `fixture-chart.svg` under `assets/`.

[Changelog](CHANGELOG.md) · [GitHub Actions](https://github.com/llwwx/LabelAxisGuard/actions/workflows/ci.yml)

## License

[0BSD](LICENSE)
