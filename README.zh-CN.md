<p align="center">
  <img src="assets/banner.zh-CN.svg" alt="LabelAxisGuard · 分类  /  分数轴" width="960">
</p>

<h1 align="center">LabelAxisGuard</h1>

<p align="center"><strong>最大分数究竟对应哪个类别？</strong></p>

<p align="center"><img src="assets/badges.zh-CN.svg" alt="Python 3.10+ · 运行依赖 0 · 版本 0.2.1 · Ruff 0.17.8 · 许可 0BSD" width="540"></p>

<p align="center"><a href="README.md">English</a> · <strong>简体中文</strong> · <a href="examples/">示例</a> · <a href="tests/">测试</a></p>

[快速开始](#快速开始) · [集成方式](#集成方式) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [适用范围与限制](#适用范围与限制) · [开发与验证](#开发与验证)

## 为什么使用 LabelAxisGuard

样本 `a` 的分数是 `[0, 9, 1]`。从零开始计数，索引为 1 的列在模型中表示 `cat`，评估器却把它解释成 `dog`。分数没有变，三个样本的准确率却从 `1.0` 变为 `0.0`。

- 模型权重与数据集采用了不同的类别顺序。
- 先排序标签再处理并列最大值，导致预测类别改变。
- 把当前划分中未出现的类记为零召回，扭曲宏平均。

![样本 a 的最高分仍位于同一列](assets/concept.zh-CN.svg)

## 快速开始

在仓库根目录运行，使用 Python 3.10+ · 仅需标准库。

```bash
python -m pip install .
labelaxisguard examples/safe.json --summary
python -m labelaxisguard examples/safe.json --json
```

下面直接运行源码中的反例，预期退出码为 `1`。去掉 `--summary` 即可获得完整 JSON 报告。

```bash
python labelaxisguard.py examples/broken.json --summary
```

![实测命令行输出与退出码 · LabelAxisGuard](assets/demo.zh-CN.svg)

[通过报告](examples/safe-report.json) · [失败报告](examples/broken-report.json) · [原始图表](assets/demo.png)。对照案例使用合成数据。

## 集成方式

按模型顺序取最大值首次出现的位置，分别用 `model_order` 和 `expected_order` 解码同一索引。报告给出对齐到预期顺序所需的取列索引。即使两种准确率碰巧相同，仍按类别顺序是否完全一致判定。

```python
import json
from pathlib import Path
from labelaxisguard import audit

bundle = json.loads(Path("examples/broken.json").read_text(encoding="utf-8"))
order = audit(bundle)["permutation_for_expected_order"]
scores = bundle["samples"][0]["scores"]
assert [scores[k] for k in order] == [9, 1, 0]
```

在 CI 安装项目后加入下列步骤。接入实际任务时，请改用自己的输入。

```yaml
- name: Check LabelAxisGuard control
  run: python -m labelaxisguard examples/safe.json --summary
```

## 输入与输出

| 字段 | 约束与含义 |
|---|---|
| `expected_order, model_order` | 均为非空列表，标签是互不重复的非空字符串，两边集合必须相同。 |
| `samples` | 每项须有唯一 `id`、已知的 `truth`，以及按模型类别排列的有限分数。 |
| `tie_count, disagreements` | 统计最高分并列的样本数，列出两种解码结果不同的样本。 |
| `semantic_confusion, index_assumed_confusion` | 稀疏混淆计数与分类别召回率。缺席类的召回为 null，不进入宏平均。 |

失败报告中 `disagreements` 的第一项

```json
{
  "id": "a",
  "semantic": "cat",
  "index_assumed": "dog",
  "truth": "cat"
}
```

## 命令行参考

| 参数 | 作用 |
|---|---|
| `bundle` | UTF-8 JSON 文件，最多 16,000,000 字节，拒绝重复键和非有限数。 |
| `--summary` | 输出一行结论和统计量。 |
| `--json` | 输出完整报告，默认采用此格式。 |
| `--version` | 显示版本号。 |
| `-h, --help` | 查看参数和用法。 |

| 退出码 | 含义 |
|---|---|
| `0` | 检查通过，或成功显示帮助、版本。 |
| `1` | 运行完成并发现问题。 |
| `2` | 参数、数据或输入文件无效。 |

## 适用范围与限制

以明确声明的类别名为准。工具无法推断同义词、补全缺失类或评估校准性。存在并列分数时，重映射仍需保留原模型的决胜规则。

## 开发与验证

请在独立环境中运行，并确保 `dist/` 为空。[CI](.github/workflows/ci.yml) 覆盖 Linux、Windows 和 macOS 上的 Python 3.11、3.12。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python tools/check_release.py --install
python -m unittest discover -s tests -v
```

[发布检查](tools/check_release.py) 会在临时目录中调用安装后的命令。若要单独重新生成原始图表，安装 `matplotlib` 后运行 `python assets/render_demo.py`，结果为 `assets/` 下的 `demo.png` 与 `fixture-chart.svg`。

[变更记录](CHANGELOG.md) · [GitHub Actions](https://github.com/llwwx/LabelAxisGuard/actions/workflows/ci.yml)

## 许可证

[0BSD](LICENSE)
