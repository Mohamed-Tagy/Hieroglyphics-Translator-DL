# Results

Formats and naming are defined in [GUIDELINES.md](../GUIDELINES.md), section 6.

| Folder | Contents | In Git |
|---|---|---|
| `predictions/` | One file per run, written by the track that ran it | Yes |
| `metrics/` | Scores computed from prediction files by the shared scoring code (Track D) | Yes |
| `figures/` | Plots for the report, made by scripts | Yes |
| `qualitative/` | Success and failure pictures, with a note on where each input image came from | Yes, keep files small |

File names:

- Classifier: `<track>_<model>_<protocol>_seed<n>.csv`, for example `c_siamese-mnv2_p1_seed0.csv`

Do not edit files in `metrics/` by hand. Do not put a number in the report that is not in `metrics/`.
