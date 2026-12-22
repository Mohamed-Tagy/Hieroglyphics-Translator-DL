# Hieroglyphics-Translator-DL

Egyptian hieroglyph sign classification. Project for CSE 433, Emerging Topics in Computer Science, Fall 2026.

**What it does:** takes a picture of one hieroglyphic sign and names it by its Gardiner code (the standard sign catalogue, for example `G17`).

**What it does not do:** it does not find the signs on a picture of a whole inscription, and it does not translate the text into a modern language. Despite the repository name, translation is out of scope.

**Status:** planning finished, implementation in progress. No results yet.

## The question

When a sign has very few training examples, or is written in a different style, which kind of model holds up best?

Three model families are trained and tested on one unified dataset with the same splits and the same scoring code:

| Track | Model family | Models |
|---|---|---|
| B | CNN | Fine-tuned ResNet-50, Glyphnet |
| C | Metric learning | Siamese MobileNetV2 with nearest prototype |
| D | Transformer | Frozen DINOv2 with prototypes, k-NN, linear layer |

## Where to start

| If you want to | Read |
|---|---|
| Understand the plan and why it looks this way | [docs/PROJECT_IDEA.md](docs/PROJECT_IDEA.md) |
| Know the rules for working in this repository (people and AI tools) | [GUIDELINES.md](GUIDELINES.md) |
| Get the data | [data/README.md](data/README.md) |
| See who owns what and what was decided | [docs/decisions.md](docs/decisions.md) |
| Write your paper review | [docs/reviews/README.md](docs/reviews/README.md) |

## Setup

```
git clone https://github.com/Mohamed-Tagy/Hieroglyphics-Translator-DL
cd Hieroglyphics-Translator-DL
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

On Linux, Colab or Kaggle the activate line is `source .venv/bin/activate`. If you have a GPU, install the PyTorch build that matches it before `requirements.txt`; see pytorch.org.

Then follow [data/README.md](data/README.md) to download the datasets.

To score the prediction files in `results/predictions/`, run `python scripts/score_predictions.py`. The tables go to `results/metrics/`. With `--split val` it scores the validation files in `results/predictions/validation/` instead and writes to `results/metrics/validation/`; those numbers are for choosing settings only.

Track D: to compute the frozen DINOv2 features of every crop, run `python scripts/extract_features.py --config configs/transformer/dinov2-small.yaml`. They go to `data/processed/features/` (not in Git). The first run downloads the network (about 88 MB) from Hugging Face.

Track C: to train the Siamese MobileNetV2 and write its prediction files, run `python scripts/train_siamese.py --config configs/metric/siamese-mnv2_p1_seed0.yaml` (and the same for seeds 1 and 2 and for `_p3_`). A run takes about 15 to 20 minutes on a 4 GB laptop GPU. The first run also pads and resizes every crop once into `data/interim/metric_crops_128.npy` (about 1.8 GB, not in Git). Each run writes `c_siamese-mnv2` (one prototype per class) and `c_siamese-mnv2-style` (one per class and writing style) for validation and test, and saves the weights to `models/metric/`. The settings were chosen with the configs in `configs/metric/study/` (add `--validation-only`).

Track D: to classify with the nearest prototype, run `python scripts/run_prototypes.py --config configs/transformer/dinov2-small-proto_p1.yaml` (one prototype per class) or the same with `dinov2-small-proto-style_p1.yaml` (one per class and writing style). Each run writes a validation and a test prediction file. Add `--validation-only` to leave the test signs untouched.

Track D: the nearest-neighbour classifier is `python scripts/run_knn.py --config configs/transformer/dinov2-small-knn_p1.yaml`. The trained linear layer is `python scripts/run_linear.py --config configs/transformer/dinov2-small-linear_p1.yaml`; it trains once per seed in the config, on a CPU, in under a minute per seed. Both have a `_p3` config for the style-shift protocol and accept `--validation-only`.

Track D from your own code: `DinoClassifier().load("models/transformer/d_dinov2-small-linear_p1_seed0.pt").predict(images)` takes a list of PIL images and returns `(label, score)` pairs. The class is in `src/hieroglyph/classification/transformer/classifier.py`. The checkpoint is written by `scripts/run_linear.py` (it is not in Git); a prototype checkpoint (`.npz`, from `scripts/run_prototypes.py`) works the same way. The first `load` downloads DINOv2 (about 88 MB).

Track D, fine-tuned: `python scripts/finetune_dinov2.py --config configs/transformer/dinov2-small-ft_p1.yaml` trains the DINOv2 network itself, once per seed in the config (`--seed 0` for one seed; `dinov2-small-ft_p3.yaml` for the style-shift protocol). It needs a GPU and the linear layer of the same protocol and seed from `scripts/run_linear.py`, because training starts from that layer. On a 12 GB laptop GPU a seed takes about 17 minutes for P1 and about 7 for P3. After every epoch the validation signs are scored, and the epoch with the best validation macro-F1 is kept in `models/transformer/d_dinov2-small-ft_<protocol>_seed<n>.pt` (not in Git). Add `--validation-only` to leave the test signs untouched. The setting that was tried and not kept is in `configs/transformer/trials/`. From your own code: `FineTunedDinoClassifier().load("models/transformer/d_dinov2-small-ft_p1_seed0.pt").predict(images)`, from `src/hieroglyph/classification/transformer/finetune.py`. The checkpoint of seed 0 does not have to be trained again: it is in `models/track-d-demo-model.zip` (79 MB), together with its class mapping, its preprocessing settings and a note on how to load it. Unpack it and move the `.pt` file to `models/transformer/`.

Track B: to fine-tune ResNet-50, run `python scripts/train_cnn.py --config configs/cnn/resnet50_p1.yaml --seed 0` and then `python scripts/predict_cnn.py --config configs/cnn/resnet50_p1.yaml --seed 0` (the same for seeds 1 and 2 and for `resnet50_p3.yaml`). Training takes about 12 minutes per seed for P1 and about 5 for P3 on a 12 GB laptop GPU; the first run downloads the ImageNet weights of ResNet-50 (about 98 MB) through torchvision. The best epoch on the validation rows is kept in `models/cnn/<model>_<protocol>_seed<n>/best_checkpoint.pth` (not in Git). `predict_cnn.py --split val` writes the validation file instead. Settings that were tried and not kept are in `configs/cnn/trials/`.

Track B from your own code: `ResNetClassifier().load("models/cnn/resnet50_p1_seed0/best_checkpoint.pth").predict(images)` takes a list of PIL images and returns `(label, score)` pairs. The class is in `src/hieroglyph/classification/cnn/classifier.py`.

## Results table and figures

`python scripts/make_results_assets.py` writes to `results/figures/`:

- `all_tracks_table.md` and `all_tracks_table.tex`: every model of every track on P1 and P3, read from `results/metrics/classification_summary.csv`. Run it again after new prediction files are scored.
- `d_examples_linear.png`: test signs that the DINOv2 linear layer labels right and wrong. This figure needs the built dataset.
- `confusion_categories.png` and `confusion_signs.png`: confusion tables of the fine-tuned DINOv2 (seed 0). The first shows which Gardiner category is taken for which on the P1 and the P3 test signs, the second the 20 most frequent test signs of P1. The counts are in `confusion_categories_p1.csv` and `confusion_categories_p3.csv`, and `confusion_pairs.md` lists the most frequent mistakes sign by sign. The code is in `src/hieroglyph/evaluation/confusion.py`.

## Existing code and pretrained models

What we did not write ourselves, as used by the code on `main`:

| What | Used by | For |
|---|---|---|
| DINOv2 ViT-S/14, weights `facebook/dinov2-small` from Hugging Face at a fixed revision (Apache 2.0) | Track D | Frozen network that turns a crop into 384 numbers; no weight is changed. It is also the starting point of the fine-tuned model, whose weights are then trained on our signs. |
| MobileNetV2 with ImageNet weights from torchvision (`IMAGENET1K_V1`) | Track C | Starting point of the Siamese network, which is then trained on our signs. |
| ResNet-50 with ImageNet weights from torchvision (`IMAGENET1K_V2`) | Track B | Starting point of the CNN; all of its weights are then trained on our signs. |
| PyTorch and torchvision | Tracks B, C, D | Running and training the networks. |
| Hugging Face `transformers` | Track D | Loading DINOv2. |
| NumPy, pandas, Pillow, matplotlib, PyYAML, tqdm | All | Arrays, tables, pictures, plots, config files, progress bars. |

Written by us: the unified dataset and its splits, the scoring code, the prototype, nearest-neighbour and linear classifiers on DINOv2 features, the DINOv2 fine-tuning, the CNN training and prediction scripts, and the Siamese training.

## Repository layout

```
configs/      one YAML file per experiment, grouped by track
data/         datasets (not in Git) and the shared split files (in Git)
src/hieroglyph/   reusable code: data, evaluation, classification
scripts/      command-line entry points
notebooks/    exploration and Colab runners
tests/        tests for shared code
models/       trained weights (not in Git)
results/      prediction files, metrics, figures, example pictures
docs/         plan, decisions, reviews, report
```

The full tree with owners is in [GUIDELINES.md](GUIDELINES.md), section 4.

## Data and licences

- Pyramid of Unas dataset: Franken and van Gemert, 2013. Research use.
- MMM and MEH datasets: Golyadkin et al., 2025. CC BY-SA 4.0.

Datasets and model weights are not stored in this repository. Full references are in [docs/PROJECT_IDEA.md](docs/PROJECT_IDEA.md).
