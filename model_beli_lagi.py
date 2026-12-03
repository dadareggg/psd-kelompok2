"""Model klasifikasi niat beli ulang (Yes / Maybe / No) untuk dashboard.

Data timpang (Yes sekitar 85%), jadi memakai class_weight="balanced": salah
menebak Maybe atau No diberi bobot kesalahan lebih besar daripada Yes.
Prediksi tiap ulasan berasal dari validasi silang 5-lipat (ulasan itu tidak
ikut melatih model yang menebaknya).

Jalankan dari folder proyek:  python scripts/model_beli_lagi.py
Hasil: data/klas_prediksi.csv dan data/klas_importance.csv
"""
import os

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.inspection import permutation_importance
from sklearn.metrics import classification_report
from sklearn.model_selection import (StratifiedKFold, cross_val_predict,
                                     train_test_split)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
d = pd.read_csv(os.path.join(DATA, "data_bersih.csv"))
d["harga_mid"] = (d.harga_min + d.harga_max) / 2
d["n_kata"] = d.review_final.str.split().str.len()
d["sub_mean"] = d[[c for c in d if c.startswith("sub_rating")]].mean(axis=1)
skin = d.reviewer_skin_types.str.get_dummies(sep="; ")
skin.columns = ["skin_" + c.strip() for c in skin.columns]
num = ["rating", "sub_rating_efektivitas", "sub_rating_kemasan",
       "sub_rating_tekstur", "sub_rating_kualitas_harga", "harga_min",
       "harga_max", "harga_mid", "n_kata", "sub_mean"]
cat = ["brand", "lama_penggunaan"]
X = pd.concat([d[num + cat + ["review_final"]], skin], axis=1)
y = d.beli_lagi

pre = ColumnTransformer([
    ("num", "passthrough", num + list(skin.columns)),
    ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=10,
                          sparse_output=False), cat),
    ("txt", Pipeline([("t", TfidfVectorizer(min_df=20, max_features=300,
                                             sublinear_tf=True))]),
     "review_final")], sparse_threshold=0)
model = Pipeline([("p", pre), ("m", HistGradientBoostingClassifier(
    max_iter=300, learning_rate=0.06, class_weight="balanced",
    random_state=42))])

# prediksi out-of-fold untuk semua ulasan
skf = StratifiedKFold(5, shuffle=True, random_state=42)
proba = cross_val_predict(model, X, y, cv=skf, method="predict_proba")
classes = np.array(sorted(y.unique()))
pred = classes[proba.argmax(1)]
print(classification_report(y, pred, digits=3))
out = d[["nama_produk", "brand", "rating"]].copy()
out["aktual"], out["prediksi"] = y, pred
for i, c in enumerate(classes):
    out["prob_" + c] = proba[:, i].round(4)
out.to_csv(os.path.join(DATA, "klas_prediksi.csv"), index=False)

# permutation importance pada 20% data uji (turunnya macro F1)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y,
                                      random_state=42)
model.fit(Xtr, ytr)
pi = permutation_importance(model, Xte, yte, scoring="f1_macro", n_repeats=3,
                            random_state=42)
pd.DataFrame({"fitur": Xte.columns, "pentingnya": pi.importances_mean}
             ).sort_values("pentingnya", ascending=False).to_csv(
    os.path.join(DATA, "klas_importance.csv"), index=False)
