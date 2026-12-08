# AquaShield: LSTM Autoencoder-Based Anomaly Detection of Cyber-Physical Attacks in Water-Distribution SCADA Data

CST 9/L – Machine Learning final project by Hannah Faye Bayno and Husain Al-Zat Tan.

AquaShield studies whether unusual patterns in simulated water-distribution SCADA data from the BATADAL benchmark (https://www.batadal.net/) can be flagged for human review. The problem is binary classification (normal vs. attack), approached as unsupervised anomaly detection: the models are trained only on normal data, and the `ATT_FLAG` label is used only for evaluation. The primary model is an LSTM Autoencoder; Isolation Forest is the comparison baseline.

## Folder contents

| Item | Purpose |
|---|---|
| `datasets/` | The three original BATADAL CSV files. Notebooks 04, 07, and 09 add the `processed/`, `processed_revision/`, and `processed_v3/` folders when run. |
| `01_dataset_exploration.ipynb` | Loads the datasets and inspects their structure. |
| `02_exploratory_data_analysis.ipynb` | Plots and summarizes the sensor and actuator measurements. |
| `03_sensor_relationships.ipynb` | Examines relationships among measurements. |
| `04_data_preprocessing.ipynb` | First preprocessing pipeline; writes `datasets/processed/`. |
| `05_isolation_forest.ipynb` | Baseline Isolation Forest experiments (uses notebook 04 output). |
| `06_lstm_autoencoder.ipynb` | Baseline LSTM Autoencoder experiments, including 12/24/48-hour window comparison and a data audit (uses notebook 04 output). |
| `07_preprocessing_revision.ipynb` | Revised preprocessing: chronological 80/20 split, scaling fitted on training data only, 40 model features; writes `datasets/processed_revision/`. |
| `08_revised_model_experiments.ipynb` | Comparison of the revised (v2, 40-feature) LSTM Autoencoder and Isolation Forest, error analysis, and threshold sensitivity (uses notebook 07 output). |
| `09_data_cleaning_and_column_evaluation.ipynb` | Date/hour columns, full data-cleaning checks (including the decimal-precision fix), distribution and skewness analysis, and evaluation of every column; writes `datasets/processed_v3/`. |
| `10_v3_model_experiments.ipynb` | Trains the v2 baseline and two version 3 feature sets (v3-A, v3-B) under identical settings, selects on Training Dataset 2, and reports Test results, rare-pump analysis, flagged/missed periods, and threshold sensitivity (uses notebook 09 output). |
| `11_hyperparameter_tuning_and_evaluation.ipynb` | Tunes window length, LSTM units, and dropout (8 configurations) on the v3-A features, adds ROC-AUC and PR-AUC, checks the top configurations with time-series cross-validation, and reports final Test results against Isolation Forest (uses notebook 09 output). |
| `requirements.txt` | Package versions of the original environment. |

## Running in Google Colab

1. Upload the whole `AquaShield_submission` folder to the top level of your Google Drive ("My Drive").
2. Open a notebook in Colab (in Drive: right-click the notebook → Open with → Google Colaboratory).
3. Choose **Runtime → Run all**. The first code cell asks for permission to access your Google Drive; allow it.
4. If you put the folder somewhere else in Drive, edit `COLAB_PROJECT_PATH` in the first code cell of each notebook.

Run the notebooks in order, 01 to 11. At minimum, run 04 before 05 and 06, run 07 before 08, run 07 and 09 before 10, and run 09 before 11. Notebooks 06, 08, 10, and 11 train neural networks (notebook 11 takes about 20 minutes on a CPU); a GPU runtime (Runtime → Change runtime type) makes them faster but is not required.

If a notebook fails because of a package version, run `!pip install -r "/content/drive/MyDrive/AquaShield_submission/requirements.txt"` in a new cell, then restart the runtime and run the notebook again.

## Running locally

```
python -m venv .venv
.venv\Scripts\activate        (Windows)   or   source .venv/bin/activate   (macOS/Linux)
pip install -r requirements.txt jupyter
jupyter notebook
```

Open the notebooks from inside this folder and run them in order.

## Notes on results

- Notebooks 06, 08, 10, and 11 set a fixed random seed (42), so repeated runs on the same machine give the same results. Results can still differ slightly between computers (for example CPU vs. GPU), so the LSTM figures may not match the documentation to the last decimal place.
- All metrics measure agreement with the BATADAL `ATT_FLAG` labels, which come from a simulation and are only approximate for some attacks. A model flag is an anomaly for human review, not a confirmed cyberattack.
- The project only reads local CSV files. It does not connect to, monitor, or control any real water-distribution system.
