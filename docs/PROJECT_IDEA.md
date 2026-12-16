# Project idea and plan

CSE 433 (Emerging Topics in Computer Science), Fall 2026. Team of 3. Repository and report due **22 December 2026**.

Part 1 gives the reasons behind the plan. Part 2 is the plan. The team agreed its main shape on 11 December 2026: build one unified dataset for everyone, and give each member one model family.

Facts about papers and datasets were checked on 2026-12-11. Items we could not confirm are marked **unverified**.

---

## The idea in one paragraph

Given a picture of one hieroglyphic sign, name it by its Gardiner code (the standard catalogue number, such as `G17` for the owl). Three model families are trained and tested on the same data with the same splits and the same scoring code. We ask one question: **when a sign has very few training examples, or is written in a different style, which kind of model holds up best: a trained CNN, a metric-learning network, or a pretrained transformer used without training?**

---

## Part 1: Why the plan looks this way

### 1. Part of the question has already been answered by reference [1]

Reference [1] (the OCR-PT-CT paper) compares metric learning with a fine-tuned CNN and with HOG + SVM, and asks which copes best with rare signs. It reports the answer: metric learning wins, and the gap grows when classes are rare.

| Setting in [1] (balanced accuracy) | Metric learning | Fine-tuned CNN | HOG + SVM |
|---|---:|---:|---:|
| 140 classes, random 15% test split | 97.70% | 96.20% | 93.50% |
| 140 classes, 10 held-out pages | 93.5% | 84.20% | 88.43% |
| 222 classes, random 15% test split | 95.90% | 74.55% | 89.64% |
| 222 classes, 10 held-out pages | 88.9% | 58.75% | 78.81% |

If we only repeat this, the result is predictable and an examiner can say "the paper already told you that".

Two smaller points from the same paper:

- The abstract of [1] gives 93.87% for the CNN; the results table gives 96.20% for the same split. Quote the table, and always say which test set a number comes from.
- The paper's images are hand-copied book editions (ink drawings), not photos of stone. Its numbers do not transfer to carved walls.

**So:** keep the CNN and metric learning as a reproduction of [1], then add what [1] did not test: a pretrained transformer used without training, and a controlled test across writing styles.

### 2. The second-style dataset may not be obtainable

A test across writing styles needs a second style. The data from reference [3] would give one, but we could not confirm that this dataset is public (**unverified**), and its "13,729 signs, 310 classes" figure comes from a secondary source.

**So:** use MMM: 16,015 single-sign crops in 10 writing styles with Gardiner labels, public download, CC BY-SA 4.0. It was built for exactly this test.

### 3. Top-1 accuracy hides the hard part

The data is long-tailed. Of about 172 labels in the Unas set, 37 appear only once, and 179 crops are labelled UNKNOWN. A model can pass 90% top-1 accuracy by being good at the most common signs and useless on the rest.

**So:** macro-F1 and balanced accuracy are the main metrics, and every result is also reported grouped by how many training examples a sign has.

### 4. A random split leaks information

If crops from the same picture are in both training and test sets, the test is too easy. Reference [1] shows the size of this effect: its CNN drops from 96.20% to 84.20% when tested on held-out pages.

**So:** split by picture or source document, once, for everyone.

### 5. Three people with three private setups cannot be compared

This is the most common way group projects fail. If each member downloads, cleans and splits the data their own way, the final table compares three different problems.

**So:** one unified dataset, one label list, one set of splits, one scoring script. Tracks only produce prediction files.

---

## Part 2: The plan

### The unified dataset

Built once, by Track D, and used by everyone. Nobody trains on a private copy.

**Sources**

| Dataset | What it is | Size | Goes into | Licence |
|---|---|---|---|---|
| Pyramid of Unas [5] | Black-and-white book plates, every sign boxed and labelled | 10 pictures, 4,210 crops (179 UNKNOWN), 171 classes | Crops and pages | Research use; the authors ask that you have access to the source book. Read the dataset README. |
| MMM [6] | Single-sign crops grouped by writing style | 16,015 crops, 10 styles; 11,985 used (style GLH is a copy of Unas and is left out) | Crops | CC BY-SA 4.0 |
| MEH [2] | Full pages with a box and Gardiner code per sign | 56 pages | Pages; signs cut out as extra crops | CC BY-SA 4.0 |

MMM crops per style: ABD 2,934; BAH 360; BIO 929; DEN 1,129; GLH 4,030; MED 1,387; SPL 1,010; STH 627; STN 854; UNC 2,755.

**Two parts, one label list**

- **Crops** (for classifiers): every single-sign image, listed in `data/splits/crops.csv`.
- **Pages**: every full picture with its boxes, listed in `data/splits/pages.csv` and exported in COCO format with one class, "sign". They belong to the dataset build; the three classifiers use the crops only.
- **Labels**: `data/splits/labels.json` maps each Gardiner code to a class number. The same file is used by all tracks.

The exact columns and rules are in [GUIDELINES.md](../GUIDELINES.md), section 5.

**Splits**

Splits are made by group, where a group is one Unas picture, one MMM source document, or one MEH page. A group is never in two splits. Because crops and pages share the same groups, a classifier has never seen any sign from a test page.

Three protocols use these splits:

| Protocol | Train on | Test on | Answers |
|---|---|---|---|
| P1, standard | Train split, all sources | Test split, all sources; also reported per source | How good is each model overall? |
| P2, rare signs | Same models as P1 | P1 test results grouped by training examples per sign: 0, 1, 2 to 5, 6 to 20, more than 20 | Which model copes with rare signs? |
| P3, style shift | MMM styles ABD, BIO, DEN, MED, SPL, STH, UNC (drawn, printed and font signs) | MMM styles BAH and STN (photographed carved stone) | Which model loses least when the style changes? |

P2 needs no extra training. P3 needs one extra training run per trained model. The held-out styles are chosen during the data audit and written in [decisions.md](decisions.md).

**Data audit (first two days, before the data is frozen)**

Confirm and write down:

- The Unas page pictures and box files are obtainable. The Hugging Face mirror lists only the crops and language-model files; the pictures and box files are in the original archive linked from https://github.com/morrisfranken/glyphreader.
- How many classes Unas, MMM and MEH share after label clean-up.
- How many classes have 1, 2 to 5, 6 to 20 and more than 20 training examples.
- What each MMM style code means (read the MMM paper) and which styles to hold out for P3.
- Whether MEH pages are photos or drawings.

**Fallback.** If the unified dataset is not frozen by the evening of 13 December, everyone starts on Unas crops alone and MMM and MEH are merged in when ready.

**Outcome of the audit (16 December).** The dataset is built: 36,245 signs, 817 classes, 66 pages. The Unas pictures and box files were obtained. MMM style GLH turned out to be a copy of the Unas crops and is left out. Styles that come from a single document are cut by reading order instead of by document. The full list of findings and decisions is in [decisions.md](decisions.md), and the counts are in `data/splits/summary.json`.

### The three tracks

Each member owns one model family and reviews the paper behind it. Shared duties are in the last column.

| Track | Model family | Models | Compute | Paper to review | Shared duty |
|---|---|---|---|---|---|
| B | CNN | Fine-tuned ResNet-50; Glyphnet | GPU | [8] Barucci et al., 2021 | Report PDF |
| C | Metric learning | Siamese MobileNetV2 with nearest prototype | GPU | [1] Fuentes-Jimenez et al., 2025 | - |
| D | Transformer | Frozen DINOv2 with prototypes, k-nearest neighbours, linear layer | Colab or Kaggle | [7] Oquab et al., 2024 | Unified dataset and splits; shared scoring code |

Two members have NVIDIA GPUs and take B and C. The member on free Colab or Kaggle takes D, which needs little or no training. Names are filled in [decisions.md](decisions.md).

#### Each model explained simply

Every member must be able to explain every model, not only their own.

**Track B, CNN**

- *Fine-tuned ResNet-50.* Take a network pretrained on everyday photos and retrain it to output one of our classes. Use a class-weighted loss so rare signs count as much as common ones.
- *Glyphnet.* A small CNN designed for hieroglyphs and trained from scratch [8]. Comparing it with ResNet-50 shows whether pretraining on everyday photos helps.
- If time allows, also fine-tune MobileNetV2. Track C uses MobileNetV2, so this row shows what the training method changes when the network is the same.

**Track C, metric learning**

- *Siamese MobileNetV2, following [1].* Train a network so two pictures of the same sign land close together and different signs land far apart. To classify, compare a crop with the average of each class (its "prototype") and pick the nearest.
- Details from the paper: MobileNetV2 pretrained on ImageNet, top layers removed, one fully connected layer down to 128 numbers, L2 normalisation. Two copies of the network share weights and are trained with a contrastive loss on cosine similarity, using pairs of same-sign and different-sign crops.

**Track D, transformer**

- *Frozen DINOv2 with prototypes.* DINOv2 is a vision transformer trained on 142 million general images without labels. We use it as a fixed "fingerprint maker" and never train it. Average the fingerprints of each class, then pick the nearest average.
- Variants, one table row each: a k-nearest-neighbour vote, and one trained linear layer on top of the frozen features.
- Start with DINOv2 ViT-S/14 (`facebook/dinov2-small` on Hugging Face, Apache 2.0). DINOv3 is newer, but its weights sit behind a custom licence and an access form, so it is optional.

Tracks C and D both end in "find the nearest prototype". The difference is where the fingerprint comes from: a small network trained on our signs, or a large network that has never been shown a hieroglyph. That makes the comparison clean.

### Experiments

| ID | Experiment | Tracks | What we measure |
|---|---|---|---|
| E1 | Classification, protocol P1 | B, C, D | Top-1, macro-F1, balanced accuracy; overall and per source |
| E2 | Rare signs, protocol P2 | B, C, D | Macro-F1 for each group of training-set size |
| E3 | Style shift, protocol P3 | B, C, D | Accuracy and macro-F1 on held-out styles, and the drop from P1 |
| E4 | Qualitative | All | Success and failure pictures |

What we expect, and what is uncertain:

- Top-1 on Unas should pass 90% for the trained models. Macro-F1 will be much lower; how much lower is a result.
- [1] predicts that metric learning beats the CNN on rare signs. We check whether that holds on carved-wall plates and mixed styles.
- The open question is DINOv2. It has seen no hieroglyphs, yet may match or beat the trained models on rare signs and new styles. Either outcome is worth reporting.

Rules for all experiments: the shared splits, three random seeds for anything trained, mean and standard deviation in every table, and the test split is used only for final numbers.

Each track studies one or two parameters on the validation split: learning rate and class weighting (B); embedding size and loss margin (C); number of neighbours k and prototype versus linear layer (D).

### Schedule

| Date | Milestone |
|---|---|
| Fri 11 Dec | Kickoff. Tracks and names fixed. Everyone sets up the environment and starts reading their paper. |
| Fri 11 to Sun 13 Dec | D builds the unified dataset and writes the scoring script. B and C get a first model running on raw Unas crops so no time is lost. |
| Sun 13 Dec, evening | **Data freeze.** Splits committed and tagged `data-v1`. |
| Mon 14 to Wed 16 Dec | Each track gets its main model working on P1 and submits prediction files. |
| Wed 16 Dec | **Checkpoint 1.** First full results table for P1 and P2. |
| Thu 17 to Fri 18 Dec | P3 runs. Second models (Glyphnet, k-NN, linear layer). |
| Fri 18 Dec | **Checkpoint 2.** All numbers in. No new experiments after this except stretch items. |
| Sat 19 to Sun 20 Dec | Report writing, figures, success and failure pictures. Individual reviews finished. |
| Mon 21 Dec | **Code freeze.** Report PDF in the repository. One member clones the repository fresh and follows the README from start to finish. |
| Tue 22 Dec | Submit. Kept free as a buffer. |

### Stretch items, only after Checkpoint 2

| Item | Owner | What it adds |
|---|---|---|
| "Unsure" threshold | C or D | Accuracy against coverage as the similarity threshold changes; behaviour on UNKNOWN crops |
| Font prototypes | D | Draw each sign from a hieroglyph font and use it as the class prototype, so a sign with zero real examples can still be named. Python's `unicodedata.name()` gives names like `EGYPTIAN HIEROGLYPH G017`, which maps to `G17`. Expect low accuracy; the gap is the finding. |
| Vision-language model baseline | Anyone | Ask a general chat model to name cropped signs, as a zero-training reference |

### Risks

| Risk | What we do |
|---|---|
| Unified dataset is late | Fallback above: start on Unas crops, merge the rest later. |
| Labels differ between datasets | Label clean-up rules in GUIDELINES.md; unmapped labels are listed, not silently dropped. |
| A track falls behind | Raise it at the next check-in. A second member pairs on it. Second models are cut before first models. |
| DINOv2 beats everything with no training | A strong result. Explain why in the report. |

---

## References

1. D. Fuentes-Jimenez et al. The OCR-PT-CT Project: Semi-Automatic Recognition of Ancient Egyptian Hieroglyphs Based on Metric Learning. arXiv:2512.24197, 2025. https://arxiv.org/abs/2512.24197
2. M. Golyadkin et al. MEH: A Multi-Style Dataset and Toolkit for Advancing Egyptian Hieroglyph Recognition. ICCV 2025. https://openaccess.thecvf.com/content/ICCV2025/html/Golyadkin_MEH_A_Multi-Style_Dataset_and_Toolkit_for_Advancing_Egyptian_Hieroglyph_ICCV_2025_paper.html
3. R. Fuentes-Ferrer, J. Duque-Domingo, P. J. Herrera. Recognition of Egyptian hieroglyphic texts through focused generic segmentation and cross-validation voting. Applied Soft Computing 171, 112793, 2025. Dataset availability unverified; not used.
4. A. Nasser et al. HieroGlyphTranslator: Automatic Recognition and Translation of Egyptian Hieroglyphs to English. arXiv:2512.03817, 2025. https://arxiv.org/abs/2512.03817
5. M. Franken and J. C. van Gemert. Automatic Egyptian hieroglyph recognition by retrieving images as texts. ACM Multimedia, 2013. https://jvgemert.github.io/pub/FrankenACMMM13egyptian.pdf Crops mirror: https://huggingface.co/datasets/HamdiJr/Egyptian_hieroglyphs
6. M. Golyadkin et al. Evaluation of Egyptian Hieroglyph Classification Across Diverse Writing Styles. ACM Multimedia 2025. https://doi.org/10.1145/3746027.3754797 Data for [2] and [6]: https://github.com/imak-ai-lab/egyptian-hieroglyph-datasets
7. M. Oquab et al. DINOv2: Learning Robust Visual Features without Supervision. TMLR, 2024. https://arxiv.org/abs/2304.07193
8. A. Barucci et al. A Deep Learning Approach to Ancient Egyptian Hieroglyphs Classification. IEEE Access 9, 2021. Authors' code: https://github.com/GAIA-IFAC-CNR/Glyphnet PyTorch version: https://github.com/alexeyev/glyphnet-pytorch
9. A. Toutou et al. Data Contamination in Neural Hieroglyphic Translation: A Reproducibility Study. arXiv:2605.07453, 2026. https://arxiv.org/abs/2605.07453
