[M1_Scope_and_Kickoff.md](https://github.com/user-attachments/files/35976671/M1_Scope_and_Kickoff.md)
# M1 – Scope and Kickoff

**Student:** Liran Vainshtein
**Course:** AI-Enhanced Cybersecurity (NVIDIA Morpheus)
**Status:** M1 approved by the instructor

---

## 1. Project Topic (approved)

**Phishing email detection: a classical baseline (TF-IDF + Logistic Regression) compared with a transformer model (DistilBERT), with explanations (SHAP or LIME) and MITRE ATT&CK mapping (T1566, Phishing).**

- **Project type:** Type 1 (thematic extension of a lab), with elements of Type 2 (model + explainability + MITRE ATT&CK).
- **Research question:** Does the improvement in detection performance of a Transformer-based model justify its computational cost compared with a classical model?
- **Hardware:** standard CPU. One optional run on a cloud GPU may be added only to compare training times.
- **Scope decision (instructor guidance):** start with DistilBERT only. The work is not widened to several Transformer models.

An outcome in which the simple model gives a sufficient performance-to-cost ratio is a valid and valuable conclusion. The project does not assume that DistilBERT will be better.

---

## 2. Use Case

A SOC analyst receives a stream of incoming emails. Phishing is a common initial-access technique (MITRE ATT&CK T1566), and the analyst cannot read every message manually.

| Component | Description |
|---|---|
| Actor | SOC analyst who triages suspicious emails |
| Input | Email text (subject and body) |
| Output | Label (phishing / legitimate), confidence score, and an explanation of the words or phrases that influenced the decision (SHAP or LIME). Phishing detections are mapped to T1566 |
| Approach | Compare TF-IDF + Logistic Regression with DistilBERT on accuracy, error types, training time and prediction time |
| Value | The analyst receives an explained, prioritised decision instead of a bare label, and the comparison shows whether a heavier model is worth its cost |
| Constraints | Public labelled email data only (no real or private mail). Standard CPU. Optional cloud GPU run for timing comparison |

**ATT&CK mapping rule:** the mapping to T1566 is based on evidence found in the message itself (for example links, urgency, requests for credentials), not only on the classifier's output.

**Meta-AI principles:** the analyst can critically examine each model decision, verify the explanation against the message, and document their own decision. This is included in the evaluation process.

---

## 3. Success Metrics

| # | Metric | How it is measured | Preliminary target |
|---|---|---|---|
| 1 | Recall of phishing | Share of phishing emails in the test set that were detected | At least 0.90 for the best model |
| 2 | Precision and F1 | On a held-out test set not seen in training | F1 at least 0.90 |
| 3 | False Positive Rate | Legitimate emails wrongly flagged as phishing | At most 5% |
| 4 | Transformer vs. classical | Difference in F1, training time and prediction time per email | A clear report of differences, with a conclusion on whether the heavier model justifies its cost |
| 5 | Explanation quality (SHAP / LIME) | Manual review of at least 10 examples, including cases where the model is wrong: are the highlighted words reasonable (links, urgency, credential requests)? | Most explanations reasonable, with examples of failures |

**Evaluation rules:**

- Both models are evaluated on the **same test set**, and information leakage between the data splits is prevented (separate train, validation and test sets; duplicates removed across splits; fixed random seed).
- The numeric targets above are **preliminary**. The **final targets are fixed after running the baseline model and before the final evaluation**, and any change is explained in the report.
- A confusion matrix is reported for each model. Recall and False Positive Rate are always shown together.
- The explanation quality check also covers cases where the model is wrong.
- The hardware used for each experiment (laptop CPU or cloud GPU) is recorded in the report.

---

## 4. GitHub Repository Plan

**Repository:** the existing personal repository
[`liran-cybersecurity`](https://github.com/liranv2001-ops/liran-cybersecurity)
(labs are in `labs/`; the final project is in `final-project/`).

```
liran-cybersecurity/
├── labs/
└── final-project/
    ├── M1_Scope_and_Kickoff.md
    ├── README.md            (overview, setup, how to run, main results)
    ├── requirements.txt
    ├── .gitignore
    ├── data/                (README only: source, license, download steps)
    ├── notebooks/           (exploration, results and explanation demos)
    ├── src/                 (Python code: data preparation, training, evaluation, explainability)
    ├── tests/               (normal and abnormal input checks)
    ├── results/             (plots, tables, confusion matrices)
    └── docs/                (architecture, evaluation plan, report, presentation)
```
