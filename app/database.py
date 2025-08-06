from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, configure_mappers
from sqlalchemy_continuum import make_versioned
from sqlalchemy_continuum.plugins import PropertyModTrackerPlugin
import os
from dotenv import load_dotenv
from sqlalchemy_continuum.manager import VersioningManager

load_dotenv()

# Configuración de SQLAlchemy-Continuum
make_versioned(user_cls=None, plugins=[PropertyModTrackerPlugin()])
VersioningManager = VersioningManager()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("Define la variable de entorno DATABASE_URL con tu conexión a PostgreSQL")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Configura mappers tras definir modelos con versionado
configure_mappers()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()