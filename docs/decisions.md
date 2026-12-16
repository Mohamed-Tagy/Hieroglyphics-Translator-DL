# Decision log

Newest entries at the bottom. One entry per decision: date, what was decided, why, who agreed. If an entry changes a rule in [GUIDELINES.md](../GUIDELINES.md), update that file in the same pull request.

## Team

| Track | Member | GitHub username | Compute |
|---|---|---|---|
| B, CNN + report | to fill in | | Local GPU |
| C, metric learning | to fill in | | Local GPU |
| D, transformer + unified dataset and scoring code | to fill in | | Colab or Kaggle |

## Dates

| What | Date |
|---|---|
| Data freeze (`data-v1`) | Sun 13 Dec 2026 |
| Checkpoint 1: first P1 and P2 table | Wed 16 Dec 2026 |
| Checkpoint 2: all numbers in | Fri 18 Dec 2026 |
| Code freeze, report PDF in repository | Mon 21 Dec 2026 |
| Repository and report due | Tue 22 Dec 2026 |

## Links

| What | Link |
|---|---|
| Shared drive for data and weights | to fill in |
| Group chat | to fill in |

## Open questions

- What does each MMM style code stand for? The dataset does not say and the paper is not open access.
- Is the repository to be renamed, given that translation is out of scope?

## Log

### 2026-12-11: Scope and organisation

- Compare three kinds of model on one task, naming single hieroglyphic signs: a fine-tuned CNN, metric learning and a pretrained transformer. Details in [PROJECT_IDEA.md](PROJECT_IDEA.md).
- Build one unified dataset from Pyramid of Unas, MMM and MEH. Everyone uses the same splits and the same scoring code.
- Three tracks, one model family per member: CNN, metric learning, transformer.
- Git workflow: short branches, pull request to `main`, one approval from another track.
- Compute: two members have NVIDIA GPUs (tracks B, C); one uses free Colab or Kaggle (track D).
- The data from reference [3] of the plan is not used, because its public availability could not be confirmed.

### 2026-12-16: Unified dataset built (`data-v1`)

Built by the Track D member. Numbers are in `data/splits/summary.json`.

- **Unas source.** The author's original archive is used. It has the ten page pictures and the box files.
- **MMM style GLH is left out.** It is a copy of the Unas crops: the same 171 classes and the same images, padded to a square. Keeping it would put the same signs in train and test.
- **MEH `Non-egypt` boxes are left out** (362 boxes). They are not hieroglyphs.
- **Size.** 36,245 signs (4,210 Unas, 11,985 MMM, 20,050 MEH), 817 classes, 66 pages (10 Unas, 56 MEH). 414 signs are `UNKNOWN`.
- **Split rule.** Never by single sign. A style with three or more documents is split by whole document. A style from one document (ABD, MED, STH, STN) is cut by reading order: 70% train, 10% validation, 20% test.
- **P3.** Train on MMM styles ABD, BIO, DEN, MED, SPL, STH, UNC (drawn, printed and font signs). Test on BAH and STN (photographed carved stone). Unas and MEH are not used in P3.
- **Remarks in MEH labels.** Uncertain signs become `UNKNOWN`. Damaged, variant and hieratic signs keep their code; the remark is in the `note` column.
- **New columns in `crops.csv`:** `page_id`, `raw_label`, `note`. GUIDELINES.md section 5 is updated.
- **Changed from the plan of 11 December:** MMM contributes 11,985 signs, not 16,015. P2 gets a group for classes with no training example (66 classes, 57 test signs).
- **Still to do:** tag the last dataset commit `data-v1`. Every member then runs the two build commands in `data/README.md`.

### 2026-12-16: Scoring code for classifiers

Written by the Track D member. Rules are in [GUIDELINES.md](../GUIDELINES.md), section 6.

- **One command.** `python scripts/score_predictions.py` reads every prediction file and writes `results/metrics/classification_runs.csv` and `classification_summary.csv`.
- **Headline row.** `main`: test signs whose class has at least one training example. `UNKNOWN` signs are never scored.
- **Macro-F1 and balanced accuracy** average over the classes that have test signs. A class that is only predicted has no term of its own.
- **P2 groups** use the recall and F1 each class has in `main`, so the groups average back to the `main` macro-F1.
- **A wrong file gives no numbers.** A missing crop, an extra crop, a label outside `labels.json` or a bad file name stops the script.
- **Prediction file rules made exact:** P1 files hold every `split == test` row, `UNKNOWN` rows included. Model names have no underscore. `top5` starts with `pred_label`.
- **Not covered:** the contract has no top-5 accuracy; the `top5` column is checked but not scored.
