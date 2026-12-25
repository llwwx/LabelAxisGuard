"""Audit explicit class-score axis mappings."""

import math


def audit(b):
    expected, model = b["expected_order"], b["model_order"]
    for seq in (expected, model):
        if (
            not isinstance(seq, list)
            or not seq
            or not all(isinstance(v, str) and v for v in seq)
            or len(set(seq)) != len(seq)
        ):
            raise ValueError("label orders must contain unique strings")
    if set(expected) != set(model):
        raise ValueError("label sets differ; cannot align")
    positions = {name: i for i, name in enumerate(model)}
    samples = b["samples"]
    if not isinstance(samples, list) or not samples:
        raise ValueError("samples required")
    seen = set()
    semantic = naive = ties = 0
    rows = []
    from collections import Counter

    semantic_matrix = Counter()
    naive_matrix = Counter()
    support = Counter()
    for x in samples:
        i = x["id"]
        truth = x["truth"]
        scores = x["scores"]
        if not isinstance(i, str) or not i or i in seen or truth not in positions:
            raise ValueError("duplicate/invalid id or truth")
        seen.add(i)
        if len(scores) != len(model) or not all(
            type(v) in (int, float) and math.isfinite(v) for v in scores
        ):
            raise ValueError("finite score vector must match class count")
        best = max(scores)
        k = scores.index(best)
        ties += sum(v == best for v in scores) > 1
        a, z = model[k], expected[k]
        semantic += a == truth
        naive += z == truth
        semantic_matrix[(truth, a)] += 1
        naive_matrix[(truth, z)] += 1
        support[truth] += 1
        if a != z:
            rows.append({"id": i, "semantic": a, "index_assumed": z, "truth": truth})

    def pack(matrix):
        counts = [
            {"truth": t, "prediction": p, "count": n}
            for (t, p), n in sorted(matrix.items())
        ]
        recall = {
            k: matrix[(k, k)] / support[k] if support[k] else None for k in expected
        }
        vals = [v for v in recall.values() if v is not None]
        return {
            "cells": counts,
            "recall": recall,
            "macro_recall_on_present_classes": sum(vals) / len(vals),
        }

    return {
        "semantic_confusion": pack(semantic_matrix),
        "index_assumed_confusion": pack(naive_matrix),
        "pass": expected == model,
        "permutation_for_expected_order": [positions[x] for x in expected],
        "sample_count": len(samples),
        "semantic_accuracy": semantic / len(samples),
        "index_assumed_accuracy": naive / len(samples),
        "tie_count": ties,
        "disagreements": rows,
    }


def main(argv=None):
    import argparse, json, sys
    from pathlib import Path

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle", type=Path)
    a = p.parse_args(argv)
    try:
        if a.bundle.stat().st_size > 16_000_000:
            raise ValueError("input exceeds 16 MB")
        b = json.loads(
            a.bundle.read_text(encoding="utf-8"),
            parse_constant=lambda x: (_ for _ in ()).throw(
                ValueError("nonfinite number")
            ),
        )
        r = audit(b)
        print(json.dumps(r, indent=2, ensure_ascii=True, allow_nan=False))
        return 0 if r["pass"] else 1
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        ImportError,
        OverflowError,
        AttributeError,
        IndexError,
        ArithmeticError,
        RecursionError,
    ) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
