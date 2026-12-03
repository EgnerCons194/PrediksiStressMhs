"""Training + perbandingan algoritma + tuning hyperparameter (GridSearchCV, 5-fold CV).
Dataset: data/StressLevelDataset.csv (1100 baris, 20 fitur, target stress_level 0/1/2).
Jalankan: python train_model.py
"""
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, classification_report, confusion_matrix,
                             f1_score, precision_recall_fscore_support)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from config import FITUR_KEYS, KELAS, LABEL, TARGET_MAP

BASE = Path(__file__).parent
CSV_PATH = BASE / "data" / "StressLevelDataset.csv"
SEED = 42

# Kandidat algoritma + grid hyperparameter masing-masing (prefix clf__ karena dipakai di Pipeline)
KANDIDAT = {
    "Random Forest": (RandomForestClassifier(random_state=SEED), {
        "clf__n_estimators": [100, 200, 300],
        "clf__max_depth": [None, 10, 20],
        "clf__min_samples_leaf": [1, 2, 4],
        "clf__max_features": ["sqrt", "log2"]}),
    "Logistic Regression": (LogisticRegression(max_iter=3000), {
        "clf__C": [0.01, 0.1, 1, 10]}),
    "Gradient Boosting": (GradientBoostingClassifier(random_state=SEED), {
        "clf__n_estimators": [100, 200],
        "clf__learning_rate": [0.05, 0.1],
        "clf__max_depth": [2, 3]}),
}


def main():
    # 1. Muat dataset
    df = pd.read_csv(CSV_PATH)
    print(f"[INFO] Dataset dimuat: {df.shape[0]} baris, {len(FITUR_KEYS)} fitur + 1 target")

    # 2. Preprocessing
    print("\n[INFO] Missing value per kolom (sebelum):", int(df.isna().sum().sum()), "total")
    df = df.dropna(subset=["stress_level"])
    df[FITUR_KEYS] = df[FITUR_KEYS].fillna(df[FITUR_KEYS].median())
    df["tingkat_stres"] = df["stress_level"].map(TARGET_MAP)
    distribusi = df["tingkat_stres"].value_counts().reindex(KELAS).to_dict()
    print("[INFO] Distribusi kelas:", distribusi)

    X, y = df[FITUR_KEYS], df["tingkat_stres"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=SEED, stratify=y)
    print(f"[INFO] Data latih: {len(X_train)} | Data uji: {len(X_test)} (80:20)")

    # 3. Cross-validation + tuning untuk tiap algoritma
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    perbandingan, rf_gs = [], None
    print("\n" + "=" * 70 + "\n PERBANDINGAN ALGORITMA (GridSearchCV, 5-fold CV pada data latih)\n" + "=" * 70)
    for nama, (est, grid) in KANDIDAT.items():
        pipe = Pipeline([("scaler", StandardScaler()), ("clf", est)])
        gs = GridSearchCV(pipe, grid, cv=cv, scoring="accuracy", n_jobs=-1)
        gs.fit(X_train, y_train)
        pred = gs.predict(X_test)
        i = gs.best_index_
        row = {"nama": nama,
               "cv_mean": round(float(gs.cv_results_["mean_test_score"][i]), 4),
               "cv_std": round(float(gs.cv_results_["std_test_score"][i]), 4),
               "test_acc": round(accuracy_score(y_test, pred), 4),
               "test_f1": round(f1_score(y_test, pred, average="macro"), 4),
               "params": {k.replace("clf__", ""): v for k, v in gs.best_params_.items()}}
        perbandingan.append(row)
        print(f"{nama:<20} CV={row['cv_mean']:.4f} (+/-{row['cv_std']:.4f})  "
              f"Test Acc={row['test_acc']:.4f}  Test F1={row['test_f1']:.4f}")
        print(f"{'':<20} parameter terbaik: {row['params']}")
        if nama == "Random Forest":
            rf_gs = gs

    # 4. Evaluasi lengkap model yang dipakai website: Random Forest hasil tuning
    best = rf_gs.best_estimator_
    scaler, model = best.named_steps["scaler"], best.named_steps["clf"]
    pred = best.predict(X_test)
    acc = accuracy_score(y_test, pred)
    cm = confusion_matrix(y_test, pred, labels=KELAS)
    print("\n" + "=" * 70 + "\n HASIL EVALUASI RANDOM FOREST (SETELAH TUNING) PADA DATA UJI\n" + "=" * 70)
    print(f"Accuracy Score : {acc:.4f} ({acc * 100:.2f}%)")
    print("\nConfusion Matrix (baris=aktual, kolom=prediksi):")
    print(pd.DataFrame(cm, index=[f"Aktual {l}" for l in KELAS],
                       columns=[f"Pred {l}" for l in KELAS]).to_string())
    print("\nClassification Report:")
    print(classification_report(y_test, pred, labels=KELAS, digits=4))

    # 5. Simpan model, scaler, dan metrik (dibaca halaman Home)
    joblib.dump(model, BASE / "stress_model.pkl")
    joblib.dump(scaler, BASE / "scaler.pkl")
    p, r, f, _ = precision_recall_fscore_support(y_test, pred, labels=KELAS, average=None)
    rf_row = perbandingan[0]
    metrics = {
        "accuracy": round(acc, 4), "labels": KELAS,
        "precision": [round(v, 4) for v in p], "recall": [round(v, 4) for v in r],
        "f1": [round(v, 4) for v in f], "confusion_matrix": cm.tolist(),
        "n_total": int(len(df)), "n_train": int(len(X_train)), "n_test": int(len(X_test)),
        "n_fitur": len(FITUR_KEYS), "distribusi": {k: int(v) for k, v in distribusi.items()},
        "cv_folds": 5, "cv_mean": rf_row["cv_mean"], "cv_std": rf_row["cv_std"],
        "best_params": rf_row["params"], "perbandingan": perbandingan,
        "importance": {k: round(float(v), 4) for k, v in
                       sorted(zip(FITUR_KEYS, model.feature_importances_), key=lambda t: -t[1])},
    }
    (BASE / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print("[OK] Tersimpan: stress_model.pkl, scaler.pkl, metrics.json")


if __name__ == "__main__":
    main()
