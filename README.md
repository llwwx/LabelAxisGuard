# LabelAxisGuard

![Actual positive/negative fixture demo](assets/demo.png)

**Expose classifier score-column label permutations before metric reporting.**

## Why
Models can have the same number of classes but a different label order. Their logits still have the right shape, and a naive evaluator can silently compute the wrong accuracy.

```sh
python labelaxisguard.py examples/broken.json
python labelaxisguard.py examples/safe.json
```
Bundle includes expected_order, model_order (unique semantic label strings with same label set), samples [{id,truth,scores}]. Reports explicit permutation, semantic accuracy, naive index accuracy and per-sample disagreements. Exit 1 if order differs, even if metrics happen to coincide. Ties are resolved in original model order and explicitly counted. No guesswork about names or aliases. The declared labels must be trusted; no assertion about model calibration.

中文：class id 与语义名称顺序不一致会导致指标失真。检查显式类别映射，把 logits 按模型真实语义解码，与错误的下标解码比较。不会改原数据。

## Development

Run `python -m unittest discover -s tests -v` from this directory. Install from this checkout with `python -m pip install .` to use `labelaxisguard`. Not a published registry package. License: 0BSD.

## Release example

Actual CLI output is saved in `examples/safe-report.json` and `examples/broken-report.json`. The demos deliberately exercise positive and negative cases; these are synthetic fixtures, not performance benchmarks. Both exit codes are tested.

GitHub Actions builds the sdist and wheel on Linux, macOS and Windows (Python 3.11/3.12), installs the wheel and verifies the console entry point outside the source tree. Hosted CI has not run yet. For a local release check, use a fresh virtual environment: install `build`, run `python -m build`, then `python tools/check_release.py --install` and the tests from the repository root.

## v0.2.0 improvements

Adds semantic and index-assumed sparse confusion matrices, per-class recall and macro recall over present classes. Unobserved classes use null, never zero-filled. 类别轴问题不仅能看准确率偏差，也能看到混淆矩阵和类别级错误。

### Regenerate the demonstration graphic

`python -m pip install matplotlib` then `python assets/render_demo.py`. The included PNG and editable SVG come from the saved local fixture reports, not invented benchmarks.
