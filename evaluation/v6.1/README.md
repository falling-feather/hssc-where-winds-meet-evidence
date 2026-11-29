# Where Winds Meet translation study · v6.1 evidence

This directory contains the experimental data, analysis code and scientific figures for the Chinese-to-English translation study of *Where Winds Meet*. The design compares separately generated translations of the same passages under different delivery requirements. The original five figures are accompanied by three visual diagnostics drawn from the same v6.1 observations.

**Read the figures:** [English atlas, 8 figures](figures/figure-atlas-EN.pdf) · [中文科研图册，8 幅](figures/figure-atlas-CN.pdf) · [中文数据与复算说明](README.txt)

**Download the experiment:** [Standalone ZIP with inputs, scripts, results and all figures](https://raw.githubusercontent.com/falling-feather/hssc-where-winds-meet-evidence/main/evaluation/WWM-V61-20261129-public-evidence.zip)

| Research question | Data and results | Figure |
|---|---|---|
| How does shortening relate to holistic fidelity for a matched passage and deployment? | [1,422 form pairs](inputs/form_pairs.csv), [474 scored pairs](results/paired_first_draws.csv), [fixed-effect estimates and intervals](results/paired_length_fidelity_model.csv) | [Cap transitions](figures/previews/Fig2_EN.png) · [Partial regression and sensitivity](figures/previews/FigS1_EN.png) |
| Which deployment–prompt choices are non-dominated under two definitions of quality? | [All 79 passages](results/pareto_all.csv) · [58 screen-evidenced passages](results/pareto_screen.csv) | [Observed frontiers](figures/previews/Fig3_EN.png) · [Membership in 10,000 family resamples](figures/previews/FigS2_EN.png) |
| Which political names, predicates and institutions can be located in each translation? | [Screening of 20 historical passages](inputs/historical_source_screen.csv), [144 complete English outputs](inputs/political_outputs.csv), [expression-level evidence](results/textual_evidence_144.csv) | [Quoted translations](figures/previews/Fig1_EN.png) · [Four passages](figures/previews/Fig4_EN.png) · [All 18 pairs for Yingying’s line](figures/previews/FigS3_EN.png) |
| What does passing a checklist imply about a whole-line assessment or an editorial decision? | [First draws](inputs/first_draws.csv), [common model panel](inputs/panel.csv), [same-cohort P5 decisions](results/same_p5_decisions.csv), [numerical audit outcomes](inputs/numerical_weighted_results.csv) | [Judges and verifiable consequences](figures/previews/Fig5_EN.png) |

[![Frontier membership under the grade threshold and mean-grade objectives](figures/previews/FigS2_EN.png)](figures/supplementary/FigS2_EN.pdf)

### Reading the results

- The corpus has 79 admitted Chinese passages in 44 passage families. The full experiment produced 8,532 main translations. All 2,844 first draws received primary ratings. Character measurements cover all three draws, while paired comparisons involving primary grades use first draws.
- P4 provides a functional brief, scene information and any matching glossary entries. P5 also supplies a character cap and content-retention priorities. The P4 cap is assessed retrospectively. Changes in length and grade are associations between independently generated outputs.
- The Pareto analysis enumerates twelve alternatives from six deployments under P4 and P5. Both objectives use the same 79 first draws for each option. One objective is cap compliance. The quality objective uses either the share with a holistic grade of at least four or the mean holistic grade. An alternative is dominated if another is at least as good on both objectives and better on at least one. Bootstrap frequencies describe the stability of frontier membership when the observed passage families are resampled.
- The language audit covers four retrospectively selected passages from three families, with six deployments, three draws and two conditions per passage. Each row records a surface expression and its local context. The BM-030 case contains no matched glossary entry in either prompt. The study did not measure player comprehension.
- Author holistic grades form an internal comparison. [Individual numeric records](inputs/author_ratings.csv) contain only the candidate identifier and the grade. [Candidate means](inputs/author_means.csv) report the number of ratings. In the P5 decision comparison all rules face the same 70 candidates, including five with a low author mean and 56 with a high mean.

### Reproduce the analysis

Open a shell in this directory. The numerical analysis requires Python 3.10+ and NumPy. It was run with Python 3.14, NumPy 2.4.0 and Matplotlib 3.10.8. The distributed inputs can be read and analysed offline.

```sh
python -m pip install numpy
python -B analysis.py inputs results
python -B test_analysis.py
python -B validate.py .
```

`validate.py` independently checks the dominance decisions and resampling frequencies for both quality objectives and both source cohorts, the eight fixed-effect slopes, expression matches, the human comparison and the numerical audit. The seed for the new family resampling is **20261129**.

### Reproduce the figures

The five original [English legends](figures/Figure_legends_EN.txt) are provided with English EPS and Chinese vector PDF files. The [supplementary figures](figures/supplementary) add a model diagnostic (S1), a frontier stability comparison (S2), and a pair-by-pair linguistic audit (S3). S1 reports a partial R² derived from the published score and length pairs. It uses the score variation remaining after both sets of fixed effects. [Source data for the new visual diagnostics](figures/supplementary/source-data) are included.

```sh
python -m pip install matplotlib
python -B figures.py inputs results figures figures/previews
python -B supplementary_figures.py results figures/supplementary figures/previews
python -B test_supplementary.py
```

Install a Chinese font such as Noto Sans CJK SC or Microsoft YaHei for the Chinese text and the bilingual source quotation. To build the two bookmarked atlases and web previews, install PyMuPDF and Ghostscript. The atlas builder recognises `gs`, `gswin64c` or TeX Live’s `rungs`. An explicit Ghostscript executable can be supplied through `GHOSTSCRIPT`.

```sh
python -m pip install pymupdf
python -B make_figure_atlas.py figures figures figures/previews
```

### Connection to the project archive

`candidate` connects the numeric tables with the [first-draw index](https://github.com/falling-feather/hssc-where-winds-meet-evidence/blob/main/generation/first_draw_index.csv). Use the deployment and task together to look up the [frozen translation](https://github.com/falling-feather/hssc-where-winds-meet-evidence/blob/main/generation/translations.jsonl.gz). Source identifiers connect to the [Chinese source register](https://github.com/falling-feather/hssc-where-winds-meet-evidence/blob/main/corpus/sources.csv) and the [original scoring criteria](https://github.com/falling-feather/hssc-where-winds-meet-evidence/blob/main/protocol/criteria.csv). The [prompt records](https://github.com/falling-feather/hssc-where-winds-meet-evidence/blob/main/protocol/translation_prompts.jsonl.gz) preserve what the models received.
