"""Model klasifikasi niat beli ulang (Yes / Maybe / No) untuk dashboard.

Model: Random Forest + SMOTE (mengikuti Supervised.Rmd, Nailah Afia Tsabita).
Data timpang (Yes sekitar 85%), jadi data latih diseimbangkan dengan SMOTE
(Maybe dan No dinaikkan sampai sama dengan Yes). SMOTE hanya dijalankan pada
data latih, di dalam tiap lipatan validasi silang, supaya data uji tidak bocor.

Alur (sama dengan Rmd):
  1. Fitur: harga min/maks, rating, 4 sub-rating, lama pakai (ordinal),
     panjang ulasan, dan dummy tipe kulit.
  2. Split latih/uji 80/20 (stratified).
  3. Tuning max_features (mtry) dan min_samples_leaf (min_n) dengan CV
     5-lipat pada data latih, dipilih berdasarkan F1 makro.
  4. Prediksi tiap ulasan dari validasi silang 5-lipat (ulasan itu tidak ikut
     melatih model yang menebaknya), memakai parameter terbaik.

Jalankan dari folder proyek:  python model_beli_lagi.py
Hasil: data/klas_prediksi.csv dan data/klas_importance.csv
"""
import os

import numpy as np
import pandas as pd
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import classification_report
from sklearn.model_selection import (GridSearchCV, StratifiedKFold,
                                     cross_val_predict, train_test_split)
from sklearn.preprocessing import StandardScaler

SEED = 123
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
LAMA = ["< 1 minggu", "1 minggu - 1 bulan", "1-3 bulan", "3-6 bulan",
        "6 bulan - 1 tahun", "> 1 tahun"]

d = pd.read_csv(os.path.join(DATA, "data_bersih.csv"))
d["n_kata"] = d.review_final.fillna("").str.split().str.len()
d["lama_penggunaan"] = d.lama_penggunaan.map(
    {k: i + 1 for i, k in enumerate(LAMA)})
skin = d.reviewer_skin_types.str.get_dummies(sep="; ")
skin.columns = ["skin_" + c.strip() for c in skin.columns]
num = ["harga_min", "harga_max", "rating", "sub_rating_efektivitas",
       "sub_rating_kemasan", "sub_rating_tekstur",
       "sub_rating_kualitas_harga", "lama_penggunaan", "n_kata"]
X = pd.concat([d[num], skin], axis=1)
y = d.beli_lagi
assert X.notna().all().all(), "Ada nilai kosong pada fitur"

# normalisasi sebelum SMOTE (SMOTE memakai jarak KNN), lalu Random Forest
model = Pipeline([
    ("scale", StandardScaler()),
    ("smote", SMOTE(sampling_strategy="auto", k_neighbors=5,
                    random_state=SEED)),
    ("rf", RandomForestClassifier(n_estimators=500, n_jobs=-1,
                                  random_state=SEED))])

# 1. split latih/uji 80/20 (stratified)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y,
                                      random_state=SEED)

# 2. tuning dengan CV 5-lipat pada data latih (SMOTE jalan di dalam tiap lipatan)
skf = StratifiedKFold(5, shuffle=True, random_state=SEED)
grid = {"rf__max_features": [2, 4, 6, 8, 10],
        "rf__min_samples_leaf": [2, 5, 10, 20]}
cari = GridSearchCV(model, grid, scoring="f1_macro", cv=skf, n_jobs=1)
cari.fit(Xtr, ytr)
print("Parameter terbaik:", cari.best_params_,
      "| F1 makro CV:", round(cari.best_score_, 3))
model.set_params(**cari.best_params_)

# 3. evaluasi pada data uji
model.fit(Xtr, ytr)
print("\n== Data uji (20%) ==")
print(classification_report(yte, model.predict(Xte), digits=3))

# 4. prediksi out-of-fold untuk semua ulasan (dipakai dashboard)
proba = cross_val_predict(model, X, y, cv=skf, method="predict_proba")
classes = np.array(sorted(y.unique()))
pred = classes[proba.argmax(1)]
print("== Out-of-fold, semua ulasan ==")
print(classification_report(y, pred, digits=3))
out = d[["nama_produk", "brand", "rating"]].copy()
out["aktual"], out["prediksi"] = y, pred
for i, c in enumerate(classes):
    out["prob_" + c] = proba[:, i].round(4)
out.to_csv(os.path.join(DATA, "klas_prediksi.csv"), index=False)

# 5. permutation importance pada data uji (turunnya macro F1)
pi = permutation_importance(model, Xte, yte, scoring="f1_macro", n_repeats=5,
                            random_state=SEED)
pd.DataFrame({"fitur": Xte.columns, "pentingnya": pi.importances_mean}
             ).sort_values("pentingnya", ascending=False).to_csv(
    os.path.join(DATA, "klas_importance.csv"), index=False)
print("Selesai: klas_prediksi.csv dan klas_importance.csv")
