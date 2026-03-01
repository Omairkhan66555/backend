import datetime as dt
from sqlalchemy import create_engine, Column, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base, Session

# 🔑 PASTE YOUR SUPABASE URL HERE
DATABASE_URL = "postgresql://postgres.stajtnpxbfjeskumzncl:Omairkhan$10@aws-1-ap-south-1.pooler.supabase.com:6543/postgres"

# engine
engine = create_engine(DATABASE_URL)

# session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# base
Base = declarative_base()


# 🏥 CLINIC TABLE
class Clinic(Base):
    __tablename__ = "clinics"

    id = Column(String, primary_key=True)
    name = Column(String)
    phone = Column(String)
    whatsapp = Column(String)


# 📅 APPOINTMENT TABLE
class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(String, primary_key=True)
    clinic_id = Column(String, ForeignKey("clinics.id"))
    patient_name = Column(String, index=True)
    patient_phone = Column(String)
    appointment_time = Column(DateTime)
    reason = Column(String)
    status = Column(String, default="booked")
    created_at = Column(DateTime, default=dt.datetime.utcnow)


# DB session dependency
def get_db():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()