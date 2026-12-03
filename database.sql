-- Skema database MySQL: Sistem Prediksi Tingkat Stres Mahasiswa
-- Kolom fitur menyimpan JAWABAN FORM (skala 1-5), dikonversi ke skala dataset saat prediksi.
-- PERHATIAN: tabel lama dihapus agar skema baru (20 fitur) terpakai.
CREATE DATABASE IF NOT EXISTS stres_mahasiswa
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE stres_mahasiswa;

DROP TABLE IF EXISTS riwayat_prediksi;
CREATE TABLE riwayat_prediksi (
  id                            INT AUTO_INCREMENT PRIMARY KEY,
  nama_mahasiswa                VARCHAR(100) NOT NULL,
  nim                           VARCHAR(20)  NOT NULL,
  anxiety_level                 INT          NOT NULL,
  self_esteem                   INT          NOT NULL,
  mental_health_history         INT          NOT NULL,
  depression                    INT          NOT NULL,
  headache                      INT          NOT NULL,
  blood_pressure                INT          NOT NULL,
  sleep_quality                 INT          NOT NULL,
  breathing_problem             INT          NOT NULL,
  noise_level                   INT          NOT NULL,
  living_conditions             INT          NOT NULL,
  safety                        INT          NOT NULL,
  basic_needs                   INT          NOT NULL,
  academic_performance          INT          NOT NULL,
  study_load                    INT          NOT NULL,
  teacher_student_relationship  INT          NOT NULL,
  future_career_concerns        INT          NOT NULL,
  social_support                INT          NOT NULL,
  peer_pressure                 INT          NOT NULL,
  extracurricular_activities    INT          NOT NULL,
  bullying                      INT          NOT NULL,
  hasil_prediksi                VARCHAR(20)  NOT NULL,
  prob_rendah                   FLOAT        NOT NULL,
  prob_sedang                   FLOAT        NOT NULL,
  prob_tinggi                   FLOAT        NOT NULL,
  created_at                    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;
