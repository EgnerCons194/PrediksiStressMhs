import csv
import io
import json
from pathlib import Path
from urllib.parse import quote

import joblib
import pandas as pd
from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

import models
from config import CATATAN, FITUR, FITUR_KEYS, KELAS, LABEL, ke_skala_model
from database import Base, engine, get_db, reset_legacy_prediction_table
from saran import buat_saran, faktor_utama

BASE = Path(__file__).parent
R = models.RiwayatPrediksi
app = FastAPI(title="Prediksi Stres Mahasiswa")
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
templates = Jinja2Templates(directory=BASE / "templates")

reset_legacy_prediction_table(R.__table__)
Base.metadata.create_all(bind=engine)  # buat tabel jika belum ada

try:
    model = joblib.load(BASE / "stress_model.pkl")
    scaler = joblib.load(BASE / "scaler.pkl")
except FileNotFoundError:
    model = scaler = None  # jalankan train_model.py dulu

try:
    metrics = json.loads((BASE / "metrics.json").read_text(encoding="utf-8"))
except FileNotFoundError:
    metrics = None


# ---------- fungsi bantu ----------
def hitung(jawaban: dict):
    """Jawaban form (1-5) -> skala dataset -> prediksi kelas + probabilitas.
    Urutan kolom harus sama dengan saat training."""
    X = pd.DataFrame([[ke_skala_model(f, jawaban[f["key"]]) for f in FITUR]], columns=FITUR_KEYS)
    proba = model.predict_proba(scaler.transform(X))[0]
    prob = {c: float(p) for c, p in zip(model.classes_, proba)}
    return max(prob, key=prob.get), prob


def validasi(form):
    """Kembalikan (error, nama, nim, nilai_fitur)."""
    nama = (form.get("nama_mahasiswa") or "").strip()[:100]
    nim = (form.get("nim") or "").strip()[:20]
    if model is None:
        return "Model belum tersedia. Jalankan python train_model.py terlebih dahulu.", nama, nim, {}
    if not nama or not nim:
        return "Nama dan NIM wajib diisi.", nama, nim, {}
    vals = {}
    for no, f in enumerate(FITUR, 1):
        raw = (form.get(f["key"]) or "").strip()
        if raw not in ("1", "2", "3", "4", "5"):
            return f"Pertanyaan nomor {no} belum dijawab (pilih angka 1 sampai 5).", nama, nim, {}
        vals[f["key"]] = int(raw)
    return None, nama, nim, vals


def query_riwayat(db: Session, q: str = "", hasil: str = ""):
    qs = db.query(R)
    if q.strip():
        like = f"%{q.strip()}%"
        qs = qs.filter(or_(R.nama_mahasiswa.ilike(like), R.nim.ilike(like)))
    if hasil in KELAS:
        qs = qs.filter(R.hasil_prediksi == hasil)
    return qs.order_by(R.id.desc())


def konteks_prediksi(db: Session, q: str = "", hasil: str = "", **extra):
    hitung_kelas = dict(db.query(R.hasil_prediksi, func.count()).group_by(R.hasil_prediksi).all())
    base = {"riwayat": query_riwayat(db, q, hasil).all(), "catatan": CATATAN, "pesan": None,
            "model_siap": model is not None, "error": None, "form": {},
            "fitur": FITUR, "kelas": KELAS, "q": q, "hasil": hasil,
            "dist_labels": KELAS, "dist_values": [hitung_kelas.get(k, 0) for k in KELAS]}
    base.update(extra)
    return base


def aman_csv(teks):
    """Cegah CSV injection di Excel."""
    teks = str(teks)
    return "'" + teks if teks[:1] in ("=", "+", "-", "@") else teks


# ---------- halaman ----------
@app.get("/")
def home(request: Request):
    top = list(metrics["importance"].items())[:10] if metrics else []
    return templates.TemplateResponse(request, "home.html", {
        "m": metrics, "fitur": FITUR, "label": LABEL,
        "top_labels": [LABEL[k] for k, _ in top],
        "top_values": [round(v * 100, 1) for _, v in top]})


@app.get("/prediksi")
def prediksi_page(request: Request, db: Session = Depends(get_db),
                  q: str = "", hasil: str = "", pesan: str | None = None):
    return templates.TemplateResponse(
        request, "prediksi.html", konteks_prediksi(db, q, hasil, pesan=pesan))


# CREATE
@app.post("/prediksi")
async def prediksi_create(request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    ingin_json = "application/json" in request.headers.get("accept", "")
    error, nama, nim, vals = validasi(form)
    if error:
        if ingin_json:
            return JSONResponse({"ok": False, "error": error}, status_code=400)
        return templates.TemplateResponse(
            request, "prediksi.html",
            konteks_prediksi(db, error=error, form={k: v for k, v in form.items()}), status_code=400)

    hasil, prob = hitung(vals)
    rec = R(nama_mahasiswa=nama, nim=nim, hasil_prediksi=hasil,
            prob_rendah=round(prob["Rendah"], 4), prob_sedang=round(prob["Sedang"], 4),
            prob_tinggi=round(prob["Tinggi"], 4), **vals)
    db.add(rec)
    db.commit()
    url = f"/hasil/{rec.id}"
    if ingin_json:  # dipakai script.js agar hasil dibuka di tab baru
        return JSONResponse({"ok": True, "url": url})
    return RedirectResponse(url, status_code=303)


# DETAIL: hasil + faktor utama + saran otomatis (dibuka di tab baru)
@app.get("/hasil/{rec_id}")
def hasil_page(request: Request, rec_id: int, db: Session = Depends(get_db)):
    rec = db.get(R, rec_id)
    if not rec:
        return RedirectResponse(f"/prediksi?pesan={quote('Data tidak ditemukan.')}", status_code=303)
    vals = {k: getattr(rec, k) for k in FITUR_KEYS}
    faktor = faktor_utama(model, scaler, vals) if model else []
    return templates.TemplateResponse(request, "hasil.html", {
        "rec": rec, "faktor": faktor, "saran": buat_saran(rec.hasil_prediksi, faktor, vals),
        "catatan": CATATAN,
        "jawaban": [(f["tanya"], vals[f["key"]]) for f in FITUR]})


# UPDATE
@app.get("/edit/{rec_id}")
def edit_page(request: Request, rec_id: int, db: Session = Depends(get_db)):
    rec = db.get(R, rec_id)
    if not rec:
        return RedirectResponse(f"/prediksi?pesan={quote('Data tidak ditemukan.')}", status_code=303)
    form = {"nama_mahasiswa": rec.nama_mahasiswa, "nim": rec.nim, **{k: getattr(rec, k) for k in FITUR_KEYS}}
    return templates.TemplateResponse(request, "edit.html", {
        "rec": rec, "form": form, "fitur": FITUR, "error": None})


@app.post("/edit/{rec_id}")
async def edit_save(request: Request, rec_id: int, db: Session = Depends(get_db)):
    rec = db.get(R, rec_id)
    if not rec:
        return RedirectResponse(f"/prediksi?pesan={quote('Data tidak ditemukan.')}", status_code=303)
    form = await request.form()
    error, nama, nim, vals = validasi(form)
    if error:
        return templates.TemplateResponse(request, "edit.html", {
            "rec": rec, "form": {k: v for k, v in form.items()}, "fitur": FITUR,
            "error": error}, status_code=400)
    hasil, prob = hitung(vals)  # prediksi dihitung ulang dari data baru
    rec.nama_mahasiswa, rec.nim, rec.hasil_prediksi = nama, nim, hasil
    rec.prob_rendah, rec.prob_sedang, rec.prob_tinggi = (round(prob[k], 4) for k in KELAS)
    for k, v in vals.items():
        setattr(rec, k, v)
    db.commit()
    return RedirectResponse(f"/hasil/{rec.id}", status_code=303)


# DELETE
@app.post("/hapus/{rec_id}")
def prediksi_delete(rec_id: int, db: Session = Depends(get_db)):
    rec = db.get(R, rec_id)
    if rec:
        db.delete(rec)
        db.commit()
    return RedirectResponse(f"/prediksi?pesan={quote('Data berhasil dihapus.')}#riwayat", status_code=303)


# EKSPOR CSV (mengikuti filter yang aktif)
@app.get("/ekspor-csv")
def ekspor_csv(q: str = "", hasil: str = "", db: Session = Depends(get_db)):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id", "nama_mahasiswa", "nim", *FITUR_KEYS, "hasil_prediksi",
                "prob_rendah", "prob_sedang", "prob_tinggi", "waktu"])
    for r in query_riwayat(db, q, hasil).all():
        w.writerow([r.id, aman_csv(r.nama_mahasiswa), aman_csv(r.nim), *[getattr(r, k) for k in FITUR_KEYS],
                    r.hasil_prediksi, r.prob_rendah, r.prob_sedang, r.prob_tinggi,
                    r.created_at.strftime("%Y-%m-%d %H:%M:%S")])
    return Response("\ufeff" + buf.getvalue(), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": 'attachment; filename="riwayat_prediksi.csv"'})


@app.get("/contact")
def contact(request: Request):
    anggota = [  # GANTI dengan data kelompok Anda
        {"nama": "Egner Cosntantin", "nim": "32240194", "peran": "Backend & Database",
         "kontak": "s32240194@student.ubm.ac.id"},
        {"nama": "Julianto", "nim": "32240157", "peran": "Ketua & Machine Learning",
         "kontak": "s32240157@student.ubm.ac.id"},
    ]
    return templates.TemplateResponse(request, "contact.html", {"anggota": anggota})
