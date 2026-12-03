from sqlalchemy import Column, DateTime, Float, Integer, String, func
from database import Base


class RiwayatPrediksi(Base):
    __tablename__ = "riwayat_prediksi"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nama_mahasiswa = Column(String(100), nullable=False)
    nim = Column(String(20), nullable=False)
    anxiety_level = Column(Integer, nullable=False)
    self_esteem = Column(Integer, nullable=False)
    mental_health_history = Column(Integer, nullable=False)
    depression = Column(Integer, nullable=False)
    headache = Column(Integer, nullable=False)
    blood_pressure = Column(Integer, nullable=False)
    sleep_quality = Column(Integer, nullable=False)
    breathing_problem = Column(Integer, nullable=False)
    noise_level = Column(Integer, nullable=False)
    living_conditions = Column(Integer, nullable=False)
    safety = Column(Integer, nullable=False)
    basic_needs = Column(Integer, nullable=False)
    academic_performance = Column(Integer, nullable=False)
    study_load = Column(Integer, nullable=False)
    teacher_student_relationship = Column(Integer, nullable=False)
    future_career_concerns = Column(Integer, nullable=False)
    social_support = Column(Integer, nullable=False)
    peer_pressure = Column(Integer, nullable=False)
    extracurricular_activities = Column(Integer, nullable=False)
    bullying = Column(Integer, nullable=False)
    hasil_prediksi = Column(String(20), nullable=False)
    prob_rendah = Column(Float, nullable=False)
    prob_sedang = Column(Float, nullable=False)
    prob_tinggi = Column(Float, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
