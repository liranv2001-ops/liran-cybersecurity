[M2_Architecture_and_Data.md](https://github.com/user-attachments/files/36278075/M2_Architecture_and_Data.md)
# M2 – Architecture and Data

**Student:** Liran Vainshtein
**Course:** AI-Enhanced Cybersecurity (NVIDIA Morpheus)
**Project:** Phishing email detection: TF-IDF + Logistic Regression vs. DistilBERT, with explanations and MITRE ATT&CK mapping (T1566)

---

## 1. Architecture

![Architecture diagram](architecture.png)

The pipeline runs from top to bottom:

1. **Data source:** CEAS_08 from the Zenodo collection (CC BY 4.0).
2. **Preparation:** clean text, remove duplicates, stratified train / validation / test split with a fixed seed.
3. **Two models on the same data:** the baseline (TF-IDF + Logistic Regression) and DistilBERT (fine-tuned on a subset, on CPU).
4. **Evaluation** on the same test set: recall, precision, F1, False Positive Rate, confusion matrix, training time and prediction time.
5. **Explainability** (SHAP or LIME), including wrong predictions, followed by **ATT&CK mapping (T1566)** based on evidence found in the message (links, attachments, urgency, credential requests).
6. **Analyst review (Meta-AI):** verify the explanation, challenge the decision and record the analyst's own decision.
7. **Results and report.** An optional external test set is used for evaluation only and never for training.

The ATT&CK mapping uses the general technique T1566. When the message contains clear evidence, a sub-technique is added: a link points to T1566.002 and an attachment to T1566.001. If the data contains no attachments, that sub-technique is not used.

---

## 2. Data Sources

| Item | Description |
|---|---|
| Collection | *Phishing Email Curated Datasets*, Zenodo, record 8339691: 11 labelled CSV files (1995 to 2022), about 449 MB in total |
| Link | https://zenodo.org/records/8339691 |
| License | Creative Commons Attribution 4.0 International (CC BY 4.0). Attribution is required. The underlying corpora may have their own terms, which are checked before use |
| Main dataset | `CEAS_08.csv` (about 68 MB): labelled phishing and legitimate emails, small enough for a standard CPU |
| Optional external test set | A different source from the same collection (for example `Nazario.csv` for phishing and `SpamAssasin.csv` for legitimate mail). The final choice and the label mapping are confirmed during exploratory analysis. Because it mixes sources, it is used only for evaluation (see threat T2) |
| Training size | A subset of a few thousand emails for DistilBERT on CPU. The exact size is set during exploratory analysis |
| Privacy | Public data only. No real or private emails |
| Storage | Data is not committed to the repository. `data/README.md` records the source, license and download steps |

Class balance, label quality and the number of duplicates are checked and reported in the exploratory analysis. Citation requested by the authors:

- A. I. Champa, M. F. Rabbi and M. F. Zibran, "Why phishing emails escape detection: A closer look at the failure points," ISDFS, 2024.
- A. I. Champa, M. F. Rabbi and M. F. Zibran, "Curated datasets and feature analysis for phishing email detection with machine learning," IEEE ICMI, 2024.

---

## 3. Threat Model

**Attack scenario addressed.** An attacker sends emails that imitate a trusted sender to steal credentials or deliver malware (MITRE ATT&CK T1566, Phishing). The system helps an analyst triage such emails.

**Assets to protect:** correctness of the analyst's decision, integrity of the evaluation, legal and ethical use of data, and trustworthiness of the explanations.

| ID | Threat | Where | Impact | Mitigation |
|---|---|---|---|---|
| T1 | Data leakage: duplicates or near-duplicates across train and test | Data preparation | Inflated metrics, false conclusion | Remove duplicates before splitting. One fixed split used by both models. Stratified split with a fixed seed |
| T2 | Source or style bias: the model learns dataset artefacts instead of phishing signals | Data, models | Good test score, poor real-world behaviour | Inspect top features and explanations. Optional external test set never used in training |
| T3 | Label noise or data poisoning in the public corpus | Data | Wrong learning, unreliable recall | Manual check of a sample of labels. Report known limitations of the source |
| T4 | Evasion: the attacker rewrites a phishing email (obfuscation, paraphrase) to avoid detection | Deployed model (conceptual) | Missed phishing (false negative) | Not tested in the experiments. Documented as a limitation. Recall is reported together with False Positive Rate |
| T5 | Misleading explanations: SHAP or LIME highlights words that do not reflect the real reasoning | Explainability | Analyst trusts a wrong decision | Manual review of at least 10 examples, including errors. The analyst checks the explanation against the message |
| T6 | Over-reliance on the model: the analyst accepts the label without checking | Analyst workflow | Wrong triage decisions | Meta-AI review step: verify, challenge, record own decision. Confidence score shown |
| T7 | Over-claiming from a heavier model: conclusions about DistilBERT without a fair comparison | Evaluation | Misleading conclusion | Same test set and preprocessing for both models. Final targets fixed after the baseline and before the final evaluation |
| T8 | Supply chain and data handling: unverified pretrained model or packages, license or privacy violations | Environment | Compromised code, legal issues | Pinned versions in `requirements.txt`. Model from the official source. Public data only with CC BY 4.0 cited. No secrets in the repository |

**Out of scope:** hardening the model against adaptive adversaries, deploying a real mail filter, and analysing attachments or live URLs.

---

## 4. Evaluation Plan

**Data and splits**

- Source: CEAS_08. Duplicates and near-duplicates are removed **before** splitting.
- One stratified split (train / validation / test, for example 70 / 15 / 15, fixed seed) is used by **both** models.
- Both models are trained on the **same training subset** for a fair comparison. The baseline is also run on the full training set as an extra reference.
- The test set is used **once**, for the final evaluation. Thresholds and hyperparameters are chosen on the validation set only.

**Order of work**

1. Run the baseline and record the metrics.
2. Fix the final targets (any change from the preliminary targets in M1 is explained in the report).
3. Train DistilBERT.
4. Final evaluation of both models on the test set.

**Metrics**

| Metric | Reported for |
|---|---|
| Recall, precision, F1, False Positive Rate | both models |
| Confusion matrix | both models |
| 95% bootstrap confidence intervals on the test set | F1 and recall |
| Training time and prediction time per email (same CPU) | both models |

Hardware and library versions are recorded for every run. An optional cloud GPU run, if done, is reported separately.

**Optional external test set:** a different source, never used in training, to check whether performance holds outside the training source.

**Explanation quality (SHAP / LIME):** at least 10 examples per model, including false positives and false negatives. Each is rated manually as reasonable, partly reasonable or not reasonable (for example, highlights links, urgency or credential requests, versus meaningless tokens). Failures are shown in the report.

**ATT&CK mapping check:** the mapping to T1566 (and to T1566.001 or T1566.002 where evidence exists) comes from the message, not from the classifier output alone. A manual sample is checked, and the share of detections with supporting evidence is reported.

**Test scenarios**

| Type | Examples | Expected behaviour |
|---|---|---|
| Normal | Typical phishing and legitimate emails | Correct label with confidence and explanation |
| Abnormal | Empty text, very long text, HTML only, unusual characters, obfuscated words, duplicates | No crash. Clear handling or rejection. Behaviour documented |

**Human oversight (Meta-AI):** for sampled cases the analyst verifies the explanation, challenges the decision and records their own decision. The disagreement rate between the analyst and the model is reported.

**Reproducibility:** fixed seeds, pinned `requirements.txt`, run commands in the README, and results saved in `results/`.

**Limitations (stated in the report):** a single data source, no adaptive adversary (T4), CPU-only training on a subset, and results that may not generalise to real mail.
