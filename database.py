import datetime as dt
from sqlalchemy import create_engine, Boolean, String, Integer, Column, DateTime
from sqlalchemy.orm import sessionmaker, declarative_base, Session


engine = create_engine('sqlite:///./appointments.db', connect_args={"check_same_thread": False})
sessionlocal = sessionmaker(bind=engine, autocommit = False, autoflush=False)

Base = declarative_base()

class Appointment(Base):
    __tablename__ = 'appointments'
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    client_name = Column(String, index=True)
    reason = Column(String, nullable=True)
    booking_time = Column(DateTime, nullable=False, index=True)
    cancelled = Column(Boolean, default=False)
    created_at = Column(DateTime, default=dt.datetime.utcnow)


def init_db() -> None:
        Base.metadata.create_all(bind=engine)

def get_db():
        db = sessionlocal()
        try:
            yield db
        finally:
            db.close()
