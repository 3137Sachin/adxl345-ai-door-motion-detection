"""Train a Random Forest to recognize door activity from recorded CSV files.

Each recording is cut into 1-second overlapping windows. Every window is
summarized by time and frequency features, then used to train and test the
model. The label comes from the file name (knock_<date>_<time>.csv -> knock).
At least one "idle" or "quiet" recording is required.

Usage:
    python train_data.py

Settings:
    DATA_DIR  folder holding the CSV files
    WINDOW    samples per window (400 = 1 second)
    STEP      samples between window starts

Output:
    door_model.joblib  the trained model, used by realtime_test.py

Requires: numpy, pandas, scikit-learn, joblib
"""

import re
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix

# folder that holds your CSV files (keep the r before the quotes)
DATA_DIR = r"C:\Users\Sachin Karki\Desktop\New folder"

WINDOW = 400                      # 1 second at 400 samples per second
STEP = 100                        # slide by 0.25 s
QUIET_LABELS = {"idle", "quiet"}  # names used for "nothing happening"


def features(w):
    """Turn one window (400 rows of x, y, z) into a short list of numbers."""
    w = w - w.mean(axis=0)                       # remove gravity and offsets
    out = []
    for i in range(3):
        a = w[:, i]
        d = np.abs(np.diff(a))
        spectrum = np.abs(np.fft.rfft(a))
        out += [a.std(), np.abs(a).max(), d.mean(), d.max()]
        # energy in low, middle and high frequency bands
        out += [spectrum[1:11].sum(), spectrum[11:51].sum(), spectrum[51:].sum()]
    return out


def windows(data, start, stop):
    for s in range(start, stop - WINDOW + 1, STEP):
        yield data[s:s + WINDOW]


def activity(w):
    return np.abs(np.diff(w, axis=0)).sum(axis=1).max()


recordings = []
for path in sorted(Path(DATA_DIR).expanduser().glob("*.csv")):
    # drop the date/time if present: door_open_DATE_TIME -> door_open
    label = re.sub(r"_\d{8}_\d{6}$", "", path.stem).lower()
    data = pd.read_csv(path, sep=None, engine="python")[["x", "y", "z"]].to_numpy(dtype=float)
    recordings.append((label, data))
    print(f"{path.name}: {len(data)} samples, label '{label}'")

quiet = [activity(w) for label, data in recordings if label in QUIET_LABELS
         for w in windows(data, 0, len(data))]
if not quiet:
    raise SystemExit("Need at least one idle_... or quiet_... file in DATA_DIR")
threshold = 1.5 * np.percentile(quiet, 99)

X_train, y_train, X_test, y_test = [], [], [], []
for label, data in recordings:
    cut = int(len(data) * 0.75)
    # first 75% of each file for training, last 25% for testing (no overlap)
    for start, stop, X, y in [(0, cut, X_train, y_train),
                              (cut, len(data), X_test, y_test)]:
        for w in windows(data, start, stop):
            # skip the silent gaps inside knock / door recordings
            if label not in QUIET_LABELS and activity(w) <= threshold:
                continue
            X.append(features(w))
            y.append(label)

model = RandomForestClassifier(n_estimators=200, class_weight="balanced",
                               random_state=42)
model.fit(X_train, y_train)

pred = model.predict(X_test)
print("\nTraining windows:", pd.Series(y_train).value_counts().to_dict())
print("\n" + classification_report(y_test, pred, zero_division=0))
print("Confusion matrix (rows = actual, columns = predicted)")
print(pd.DataFrame(confusion_matrix(y_test, pred, labels=model.classes_),
                   index=model.classes_, columns=model.classes_))

joblib.dump({"model": model, "window": WINDOW}, "door_model.joblib")
print("\nSaved door_model.joblib")