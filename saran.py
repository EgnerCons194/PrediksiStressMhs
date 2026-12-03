"""Analisis faktor pendorong hasil + penyusun saran otomatis."""
import pandas as pd
from config import FITUR, FITUR_KEYS, LABEL, ke_skala_5, ke_skala_model

FMAP = {f["key"]: f for f in FITUR}

# "tinggi": nilai tinggi = buruk | "rendah": nilai rendah = buruk
ARAH_BURUK = {
    "anxiety_level": "tinggi", "self_esteem": "rendah", "mental_health_history": "tinggi",
    "depression": "tinggi", "headache": "tinggi", "blood_pressure": "tinggi",
    "sleep_quality": "rendah", "breathing_problem": "tinggi", "noise_level": "tinggi",
    "living_conditions": "rendah", "safety": "rendah", "basic_needs": "rendah",
    "academic_performance": "rendah", "study_load": "tinggi",
    "teacher_student_relationship": "rendah", "future_career_concerns": "tinggi",
    "social_support": "rendah", "peer_pressure": "tinggi",
    "extracurricular_activities": "tinggi", "bullying": "tinggi",
}

# (saran bila menjadi faktor risiko, saran bila menjadi faktor pelindung)
TEKS = {
    "anxiety_level": ("Tingkat kecemasan Anda tinggi. Coba latihan pernapasan 4-7-8 atau meditasi 10 menit per hari, kurangi kafein, dan pecah tugas besar menjadi langkah kecil.",
                      "Kecemasan Anda terkendali. Pertahankan rutinitas yang menenangkan seperti olahraga ringan dan waktu istirahat teratur."),
    "self_esteem": ("Harga diri Anda tergolong rendah. Catat tiga hal kecil yang berhasil Anda lakukan setiap hari dan kurangi membandingkan diri dengan orang lain di media sosial.",
                    "Harga diri Anda baik. Terus beri apresiasi pada pencapaian kecil dan jaga lingkungan yang mendukung."),
    "mental_health_history": ("Anda memiliki riwayat gangguan mental, sehingga lebih rentan saat tekanan meningkat. Lanjutkan kontrol atau konsultasi berkala dengan psikolog atau psikiater.",
                              "Tidak ada riwayat gangguan mental. Tetap kenali tanda awal stres dan jangan ragu mencari bantuan bila muncul."),
    "depression": ("Skor depresi Anda tinggi. Jaga rutinitas harian, tetap berinteraksi dengan orang terdekat, dan segera bicarakan dengan konselor kampus atau psikolog.",
                   "Skor depresi Anda rendah. Pertahankan kebiasaan yang menjaga suasana hati: tidur cukup, bergerak, dan terhubung dengan teman."),
    "headache": ("Sakit kepala yang sering bisa dipicu stres, kurang tidur, atau dehidrasi. Minum cukup air, kurangi layar sebelum tidur, dan periksakan ke dokter bila terus berulang.",
                 "Sakit kepala jarang muncul. Pertahankan pola minum dan istirahat Anda."),
    "blood_pressure": ("Tekanan darah Anda tidak berada pada kategori normal. Kurangi garam dan kafein, rutin bergerak, dan periksakan ke fasilitas kesehatan.",
                       "Tekanan darah Anda aman. Pertahankan pola makan seimbang dan aktivitas fisik."),
    "sleep_quality": ("Kualitas tidur Anda kurang baik. Tidur dan bangun di jam yang sama, jauhkan ponsel 30 menit sebelum tidur, dan hindari kafein di sore hari.",
                      "Kualitas tidur Anda baik. Pertahankan jadwal tidur yang konsisten."),
    "breathing_problem": ("Gangguan pernapasan dapat memperburuk rasa cemas dan lelah. Hindari pemicu seperti debu atau asap, dan periksakan ke dokter bila berlanjut.",
                          "Pernapasan Anda lancar. Tetap jaga kebugaran dengan olahraga rutin."),
    "noise_level": ("Lingkungan Anda cukup bising. Gunakan penyumbat telinga atau headphone peredam bising saat belajar, atau pindah ke tempat yang lebih tenang seperti perpustakaan.",
                    "Lingkungan Anda cukup tenang, ini mendukung konsentrasi dan istirahat. Pertahankan."),
    "living_conditions": ("Kondisi tempat tinggal kurang mendukung. Rapikan ruang belajar dan tidur, perbaiki pencahayaan dan sirkulasi udara, atau cari ruang belajar alternatif.",
                          "Tempat tinggal Anda mendukung. Jaga kebersihan dan kerapian ruang."),
    "safety": ("Anda merasa kurang aman di lingkungan sekitar. Bicarakan dengan pengelola tempat tinggal atau pihak kampus, dan hindari beraktivitas sendirian di tempat sepi.",
               "Anda merasa aman, ini fondasi penting bagi kesehatan mental. Pertahankan."),
    "basic_needs": ("Kebutuhan dasar belum terpenuhi dengan baik. Susun anggaran bulanan sederhana dan manfaatkan layanan kampus seperti beasiswa, konseling, atau bantuan kemahasiswaan.",
                    "Kebutuhan dasar Anda terpenuhi. Jaga pengelolaan keuangan dan pola makan yang teratur."),
    "academic_performance": ("Prestasi akademik terasa kurang memuaskan. Temui dosen wali, bentuk kelompok belajar, dan tetapkan target mingguan yang realistis.",
                             "Prestasi akademik Anda baik. Pertahankan strategi belajar dan jangan lupa beristirahat."),
    "study_load": ("Beban belajar Anda berat. Buat prioritas dengan matriks penting-mendesak, gunakan teknik Pomodoro, dan sisihkan waktu istirahat setiap hari.",
                   "Beban belajar Anda masih terkelola. Pertahankan jadwal yang seimbang."),
    "teacher_student_relationship": ("Hubungan dengan dosen kurang baik. Manfaatkan jam konsultasi, ajukan pertanyaan lewat pesan singkat yang sopan, dan sampaikan kendala lebih awal.",
                                     "Hubungan dengan dosen baik. Terus manfaatkan bimbingan mereka."),
    "future_career_concerns": ("Kekhawatiran tentang karier cukup besar. Tulis rencana 6 bulan ke depan, ikuti kegiatan pengembangan diri, dan konsultasi ke pusat karier kampus.",
                               "Kekhawatiran karier Anda rendah. Pertahankan dengan terus membangun keterampilan."),
    "social_support": ("Dukungan sosial Anda masih kurang. Luangkan waktu menghubungi keluarga atau teman dekat dan bergabung dengan komunitas sesuai minat.",
                       "Dukungan sosial Anda baik. Pertahankan dengan menjaga komunikasi."),
    "peer_pressure": ("Tekanan teman sebaya cukup besar. Latih berkata tidak dengan sopan dan pilih lingkaran pertemanan yang saling mendukung.",
                      "Tekanan teman sebaya rendah. Pertahankan lingkungan pertemanan yang sehat."),
    "extracurricular_activities": ("Kegiatan di luar kuliah Anda cukup padat, dan pada data ini hal itu berkaitan dengan stres yang lebih tinggi. Pilih kegiatan yang benar-benar penting dan sisakan waktu untuk istirahat.",
                                   "Kegiatan di luar kuliah Anda tidak berlebihan. Pertahankan keseimbangan antara kuliah, kegiatan, dan istirahat."),
    "bullying": ("Anda mengalami perundungan, dan itu bukan salah Anda. Catat kejadiannya, laporkan ke dosen wali atau unit layanan kampus, dan ceritakan ke orang yang Anda percaya.",
                 "Anda tidak banyak mengalami perundungan. Tetap peduli pada teman yang mungkin mengalaminya."),
}


def nilai_teks(j):
    return f"{j} dari 5"


def _risiko(k, v, batas):
    return v > batas if ARAH_BURUK[k] == "tinggi" else v < batas


def faktor_utama(model, scaler, jawaban, n=3):
    """Tiga faktor utama: fitur yang penting bagi model (feature importance) DAN nilainya
    paling menyimpang dari rata-rata data latih (skor = bobot x |z-score|).
    `jawaban` = jawaban form skala 1-5, dikonversi dulu ke skala dataset."""
    vals = {k: ke_skala_model(FMAP[k], jawaban[k]) for k in FITUR_KEYS}
    skor = []
    for i, k in enumerate(FITUR_KEYS):
        z = (vals[k] - scaler.mean_[i]) / scaler.scale_[i]
        skor.append((float(model.feature_importances_[i]) * abs(float(z)), i))
    hasil = []
    for _, i in sorted(skor, reverse=True)[:n]:
        k, rata = FITUR_KEYS[i], float(scaler.mean_[i])
        hasil.append(dict(key=k, label=LABEL[k], nilai_teks=nilai_teks(jawaban[k]),
                          rata=ke_skala_5(FMAP[k], rata),
                          bobot=round(float(model.feature_importances_[i]) * 100, 1),
                          risiko=_risiko(k, vals[k], rata)))
    return hasil


def _keparahan(k, j):
    skala = (j - 1) / 4
    return skala if ARAH_BURUK[k] == "tinggi" else 1 - skala


def buat_saran(kelas, faktor, jawaban):
    """Susun ringkasan, langkah saran, dan peringatan dari hasil + faktor utama."""
    nama = [f["label"].lower() for f in faktor]
    sebut = ""
    if nama:
        sebut = " Faktor yang paling mendorong hasil ini: " + (
            nama[0] if len(nama) == 1 else ", ".join(nama[:-1]) + " dan " + nama[-1]) + "."
    ringkasan = {
        "Rendah": "Tingkat stres Anda tergolong rendah, kondisi Anda cukup seimbang.",
        "Sedang": "Tingkat stres Anda tergolong sedang. Ada tekanan yang perlu dikelola sebelum meningkat.",
        "Tinggi": "Tingkat stres Anda tergolong tinggi. Beberapa langkah di bawah ini layak dimulai sekarang.",
    }[kelas] + sebut

    langkah = [{"judul": f["label"], "risiko": f["risiko"],
                "isi": TEKS[f["key"]][0 if f["risiko"] else 1]} for f in faktor]

    if kelas != "Rendah":  # tambahan: jawaban paling ekstrem di luar tiga faktor utama
        utama = {f["key"] for f in faktor}
        ekstrem = sorted((k for k in FITUR_KEYS if k not in utama and _keparahan(k, jawaban[k]) >= 0.8),
                         key=lambda k: -_keparahan(k, jawaban[k]))[:2]
        for k in ekstrem:
            langkah.append({"judul": "Perhatikan juga: " + LABEL[k], "risiko": True, "isi": TEKS[k][0]})

    langkah.append({
        "Rendah": {"judul": "Jaga keseimbangan", "risiko": False,
                   "isi": "Pertahankan rutinitas tidur, olahraga, dan relasi sosial. Ulangi prediksi bila kondisi Anda berubah."},
        "Sedang": {"judul": "Pantau secara berkala", "risiko": False,
                   "isi": "Ulangi prediksi 2-4 minggu lagi untuk melihat perkembangan, dan ceritakan beban Anda kepada teman atau dosen wali."},
        "Tinggi": {"judul": "Jangan menghadapi sendiri", "risiko": False,
                   "isi": "Ceritakan kondisi Anda kepada orang yang dipercaya dan manfaatkan layanan konseling kampus atau psikolog."},
    }[kelas])

    depresi = ke_skala_model(FMAP["depression"], jawaban["depression"])
    cemas = ke_skala_model(FMAP["anxiety_level"], jawaban["anxiety_level"])
    peringatan = None
    if kelas == "Tinggi" or depresi >= 15 or cemas >= 15:
        peringatan = ("Jika Anda merasa sangat tertekan, sulit menjalani aktivitas harian, atau muncul pikiran untuk "
                      "menyakiti diri sendiri, segera hubungi psikolog, layanan konseling kampus, tenaga kesehatan, "
                      "atau orang terdekat. Hasil ini adalah skrining awal, bukan diagnosis.")
    return {"ringkasan": ringkasan, "langkah": langkah, "peringatan": peringatan}
