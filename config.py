"""Definisi fitur dataset StressLevelDataset.csv + pertanyaan skala 1-5 untuk form."""

KELAS = ["Rendah", "Sedang", "Tinggi"]          # target stress_level: 0, 1, 2
TARGET_MAP = {0: "Rendah", 1: "Sedang", 2: "Tinggi"}


def _f(key, label, lo, hi, hint, tanya, rendah, tinggi, tengah=None):
    """lo-hi = rentang asli di dataset; tanya = pertanyaan di form (dijawab 1-5);
    rendah/tinggi = arti jawaban 1 dan 5 (searah dengan skala dataset)."""
    return dict(key=key, label=label, min=lo, max=hi, hint=hint,
                tanya=tanya, rendah=rendah, tinggi=tinggi, tengah=tengah)


FITUR = [
    _f("anxiety_level", "Tingkat kecemasan", 0, 21, "Skor 0-21, makin tinggi makin cemas",
       "Seberapa sering Anda merasa cemas, gelisah, atau sulit rileks akhir-akhir ini?", "Tidak pernah", "Hampir setiap hari"),
    _f("self_esteem", "Harga diri", 0, 30, "Skor 0-30, makin tinggi makin percaya diri",
       "Seberapa percaya diri dan puas Anda terhadap diri sendiri?", "Sangat tidak percaya diri", "Sangat percaya diri"),
    _f("mental_health_history", "Riwayat gangguan mental", 0, 1, "0 = tidak ada, 1 = ada",
       "Apakah Anda pernah atau sedang mengalami gangguan kesehatan mental (misalnya kecemasan atau depresi)?", "Tidak pernah", "Sedang mengalami"),
    _f("depression", "Tingkat depresi", 0, 27, "Skor 0-27, makin tinggi makin depresif",
       "Seberapa sering Anda merasa sedih, murung, atau kehilangan minat pada hal yang biasa Anda sukai?", "Tidak pernah", "Hampir setiap hari"),
    _f("headache", "Sakit kepala", 0, 5, "0 = tidak pernah, 5 = sangat sering",
       "Seberapa sering Anda mengalami sakit kepala?", "Tidak pernah", "Sangat sering"),
    _f("blood_pressure", "Tekanan darah", 1, 3, "1 = rendah, 2 = normal, 3 = tinggi",
       "Bagaimana tekanan darah Anda menurut pemeriksaan terakhir?", "Rendah", "Tinggi", "Normal"),
    _f("sleep_quality", "Kualitas tidur", 0, 5, "0 = sangat buruk, 5 = sangat baik",
       "Bagaimana kualitas tidur Anda?", "Sangat buruk", "Sangat baik"),
    _f("breathing_problem", "Gangguan pernapasan", 0, 5, "0 = tidak ada, 5 = sangat berat",
       "Seberapa sering Anda mengalami sesak atau gangguan pernapasan?", "Tidak pernah", "Sangat sering"),
    _f("noise_level", "Tingkat kebisingan", 0, 5, "0 = sangat tenang, 5 = sangat bising",
       "Seberapa bising lingkungan tempat Anda belajar dan beristirahat?", "Sangat tenang", "Sangat bising"),
    _f("living_conditions", "Kondisi tempat tinggal", 0, 5, "0 = sangat buruk, 5 = sangat baik",
       "Bagaimana kondisi tempat tinggal Anda (kenyamanan, kebersihan, fasilitas)?", "Sangat buruk", "Sangat baik"),
    _f("safety", "Rasa aman", 0, 5, "0 = tidak aman, 5 = sangat aman",
       "Seberapa aman Anda merasa di lingkungan tempat tinggal dan kampus?", "Sangat tidak aman", "Sangat aman"),
    _f("basic_needs", "Pemenuhan kebutuhan dasar", 0, 5, "0 = tidak terpenuhi, 5 = sangat terpenuhi",
       "Seberapa terpenuhi kebutuhan dasar Anda (makan, tempat tinggal, biaya kuliah)?", "Sangat kurang", "Sangat terpenuhi"),
    _f("academic_performance", "Prestasi akademik", 0, 5, "0 = sangat buruk, 5 = sangat baik",
       "Bagaimana Anda menilai prestasi akademik Anda saat ini?", "Sangat buruk", "Sangat baik"),
    _f("study_load", "Beban belajar", 0, 5, "0 = sangat ringan, 5 = sangat berat",
       "Seberapa berat beban kuliah dan tugas Anda?", "Sangat ringan", "Sangat berat"),
    _f("teacher_student_relationship", "Hubungan dengan dosen/guru", 0, 5, "0 = sangat buruk, 5 = sangat baik",
       "Bagaimana hubungan Anda dengan dosen?", "Sangat buruk", "Sangat baik"),
    _f("future_career_concerns", "Kekhawatiran karier masa depan", 0, 5, "0 = tidak khawatir, 5 = sangat khawatir",
       "Seberapa besar kekhawatiran Anda tentang karier setelah lulus?", "Tidak khawatir", "Sangat khawatir"),
    _f("social_support", "Dukungan sosial", 0, 3, "0 = tidak ada, 3 = tinggi",
       "Seberapa besar dukungan yang Anda terima dari keluarga dan teman?", "Tidak ada", "Sangat besar"),
    _f("peer_pressure", "Tekanan teman sebaya", 0, 5, "0 = tidak ada, 5 = sangat besar",
       "Seberapa besar tekanan yang Anda rasakan dari teman sebaya?", "Tidak ada", "Sangat besar"),
    _f("extracurricular_activities", "Kegiatan ekstrakurikuler", 0, 5, "0 = tidak ada, 5 = sangat padat",
       "Seberapa padat kegiatan di luar kuliah yang Anda ikuti (organisasi, UKM, kerja paruh waktu)?", "Tidak ada", "Sangat padat"),
    _f("bullying", "Perundungan (bullying)", 0, 5, "0 = tidak pernah, 5 = sangat sering",
       "Seberapa sering Anda mengalami perundungan (bullying)?", "Tidak pernah", "Sangat sering"),
]
FITUR_KEYS = [f["key"] for f in FITUR]
LABEL = {f["key"]: f["label"] for f in FITUR}


def ke_skala_model(f, jawaban):
    """Jawaban 1-5 -> skala asli dataset (konversi linear, dibulatkan)."""
    return int(f["min"] + (jawaban - 1) * (f["max"] - f["min"]) / 4 + 0.5)


def ke_skala_5(f, nilai):
    """Nilai skala dataset -> skala 1-5 (untuk ditampilkan)."""
    return round(1 + (nilai - f["min"]) / (f["max"] - f["min"]) * 4, 1)


CATATAN = {
    "Rendah": "Kondisi tergolong baik. Pertahankan pola tidur, aktivitas fisik, dan relasi sosial.",
    "Sedang": "Ada tanda tekanan. Atur ulang jadwal belajar, cukupi tidur, dan ceritakan beban Anda ke teman atau dosen wali.",
    "Tinggi": "Stres tergolong tinggi. Pertimbangkan berkonsultasi dengan layanan konseling kampus atau tenaga profesional.",
}
