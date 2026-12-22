"""Every decimal number in the team report must be found in a committed file of the repository.

    python docs/report/check_numbers.py . docs/report

Allowed: numbers of the score tables (rounded to 1-4 digits, also as percentages), numbers of the
dataset summary, decimals written in the decisions log, the reading list, the README and the
guidelines, and numbers of the config files. Differences and shares quoted in the text are listed
below with the numbers they come from, and are recomputed here.
"""

import json
import re
import sys
from pathlib import Path

import pandas as pd
import yaml

repo, here = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
allowed: dict[str, str] = {}


def add(x, where):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return
    for value in (x, 100 * x):
        for digits in (1, 2, 3, 4):
            allowed.setdefault(f"{value:.{digits}f}", where)


def walk(o, where):
    if isinstance(o, dict):
        [walk(v, where) for v in o.values()]
    elif isinstance(o, list):
        [walk(v, where) for v in o]
    elif isinstance(o, (int, float)) and not isinstance(o, bool):
        add(o, where)


tables = list((repo / "results/metrics").glob("*.csv")) + list(
    (repo / "results/metrics/validation").glob("*.csv")
)
for f in tables:
    df = pd.read_csv(f)
    for c in df.select_dtypes("number").columns:
        for v in df[c].dropna().unique():
            add(v, f.name)
summary = json.loads((repo / "data/splits/summary.json").read_text(encoding="utf-8"))
walk(summary, "summary.json")
for f in list((repo / "configs").rglob("*.yaml")):
    walk(yaml.safe_load(f.read_text(encoding="utf-8")), f.name)
texts = ["docs/decisions.md", "docs/references/README.md", "README.md", "GUIDELINES.md"]
for name in texts:
    for n in re.findall(r"(?<![\w.])\d+\.\d+(?![\w])", (repo / name).read_text(encoding="utf-8")):
        add(n, name)
        allowed.setdefault(n, name)

# Differences and shares quoted in the text: recomputed from the score tables.
s = pd.read_csv(repo / "results/metrics/classification_summary.csv")
v = pd.read_csv(repo / "results/metrics/validation/classification_runs.csv")


def test(model, protocol, column, subset="main"):
    r = s[(s.model == model) & (s.protocol == protocol) & (s.subset == subset)]
    return round(float(r.iloc[0][column]), 3)


def val_run(name):
    r = v[v.run.str.contains(name + "_p1_seed0") & (v.subset == "main")]
    assert len(r) == 1, (name, len(r))
    return round(float(r.iloc[0]["macro_f1"]), 3)


derived = {
    "0.010": test("siamese-mnv2-style", "p1", "macro_f1_mean")
    - test("siamese-mnv2", "p1", "macro_f1_mean"),
    "0.106": test("dinov2-small-proto-style", "p1", "macro_f1_mean")
    - test("dinov2-small-proto", "p1", "macro_f1_mean"),
    "0.189": val_run("b_resnet50-now") - val_run("b_resnet50-invw"),
    "0.017": val_run("b_resnet50-now-pad") - val_run("b_resnet50-now"),
    "0.020": val_run("b_resnet50-now") - val_run("b_resnet50-now-noflip"),
}
for shown, value in derived.items():
    assert f"{value:.3f}" == shown, (shown, value)
    allowed[shown] = "difference recomputed from the score tables"
share = summary["test_crops_by_training_examples"][">20"] / sum(
    summary["test_crops_by_training_examples"].values()
)
assert round(100 * share) == 87 and round(100 * 6306 / 7224) == 87
# Shares of the confusion tables: recomputed from the counts next to the figures.
confusion_right = []
for protocol, shown in (("p1", "90.6"), ("p3", "69.7")):
    table = pd.read_csv(repo / f"results/figures/confusion_categories_{protocol}.csv", index_col=0)
    right = sum(int(table.loc[n, n]) for n in table.index if n in table.columns)
    assert f"{100 * right / int(table.to_numpy().sum()):.1f}" == shown, (protocol, right)
    allowed[shown] = "share recomputed from the confusion counts"
    confusion_right.append(right)
# The two chance values: a random guess among the training classes, and always answering the
# most frequent training sign, counted on the test signs of the group `main`.
crops = pd.read_csv(repo / "data/splits/crops.csv")
labelled = crops[crops.label != "UNKNOWN"]
train_counts = labelled[labelled.split == "train"].label.value_counts()
main = labelled[(labelled.split == "test") & labelled.label.isin(train_counts.index)]
most_frequent = train_counts.index[0]
hits = int((main.label == most_frequent).sum())
assert (most_frequent, hits, len(main), len(train_counts)) == ("X1", 616, 7224, 751)
assert f"{100 * hits / len(main):.1f}" == "8.5" and round(1000 / len(train_counts)) == 1
allowed["8.5"] = "always the most frequent training sign, from data/splits/crops.csv"

body = (here / "report.tex").read_text(encoding="utf-8").split("\\begin{document}")[1]
body += (repo / "results/figures/all_tracks_table.tex").read_text(encoding="utf-8")
body = re.sub(r"\\(includegraphics|vspace|hspace|setlength|node|draw)[^\n]*", " ", body)
body = re.sub(
    r"(width|height|xshift|yshift|length|sep|cm)\s*=?\s*[\d.]+\s*(cm|pt|mm|em)?", " ", body
)
body = re.sub(r"\{0\.\d+\\linewidth\}|\[\d+(\.\d+)?pt\]|=\d+\.\d+(cm|pt)", " ", body)
body = re.sub(r"\{0\.\d+\\(textwidth|linewidth)\}", " ", body)
found = sorted(set(re.findall(r"(?<![\w.])\d+\.\d+(?![\w])", body)))
missing = [n for n in found if n not in allowed]
print(len(found), "decimals in the report;", len(missing), "not traced:", missing)
# Integers with a thousands separator are checked against the dataset summary and the score tables.
ints = sorted(set(int(m.replace("{,}", "")) for m in re.findall(r"\d{1,3}(?:\{,\}\d{3})+", body)))
known = set(confusion_right) | {len(main)}


def walk_int(o):
    if isinstance(o, dict):
        [walk_int(x) for x in o.values()]
    elif isinstance(o, list):
        [walk_int(x) for x in o]
    elif isinstance(o, (int, float)) and not isinstance(o, bool) and float(o).is_integer():
        known.add(int(o))


walk_int(summary)
for f in tables:
    df = pd.read_csv(f)
    for c in df.select_dtypes("number").columns:
        known.update(int(x) for x in df[c].dropna().unique() if float(x).is_integer())
c = summary["crops_by_source"]
for split in ("train", "val", "test"):
    known.add(sum(c[src][split] for src in c))
for src in c:
    known.add(sum(c[src].values()))
# Pairs per epoch of the Siamese network (its configs) and the weight ratio of the first
# ResNet-50 version, which is also the number of training examples of the largest class.
known.update({24000, int(train_counts.iloc[0])})
print(len(ints), "large whole numbers;", "not traced:", [n for n in ints if n not in known])
