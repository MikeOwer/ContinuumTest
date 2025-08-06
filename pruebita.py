# main.py
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.orm import sessionmaker, Session, relationship, declarative_base
from sqlalchemy_continuum import make_versioned
from sqlalchemy_continuum.plugins import ActivityPlugin
import os

# 1. Configuración inicial
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql+psycopg2://postgres:postgres@localhost:5432/fastapi_proyectos"
)

# 2. Configurar SQLAlchemy Continuum ANTES de crear los modelos
make_versioned(plugins=[ActivityPlugin()])

# 3. Creación de la base declarativa
Base = declarative_base()

# 4. Definición de modelos
class Autor(Base):
    __tablename__ = 'autores'
    __versioned__ = {}
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    libros = relationship("Libro", back_populates="autor")

class Libro(Base):
    __tablename__ = 'libros'
    __versioned__ = {}
    
    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String(200), nullable=False)
    autor_id = Column(Integer, ForeignKey('autores.id'))
    autor = relationship("Autor", back_populates="libros")

# 5. Configuración de la base de datos
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 6. Crear aplicación FastAPI
app = FastAPI(
    title="Sistema Bibliotecario con Historial",
    description="API para gestionar autores y libros con tracking de cambios",
    version="1.0.0"
)

# 7. Evento de inicio para crear tablas
@app.on_event("startup")
def startup_event():
    # Crear extensión hstore en PostgreSQL si no existe
    with engine.connect() as conn:
        conn.execute("CREATE EXTENSION IF NOT EXISTS hstore;")
        conn.commit()
    
    # Crear todas las tablas
    Base.metadata.create_all(bind=engine)

# 8. Dependencia para obtener sesión de base de datos
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 9. Endpoints para autores
@app.post("/autores/", response_model=dict)
def crear_autor(nombre: str, db: Session = Depends(get_db)):
    autor = Autor(nombre=nombre)
    db.add(autor)
    db.commit()
    db.refresh(autor)
    return {"id": autor.id, "nombre": autor.nombre, "mensaje": "Autor creado"}

@app.put("/autores/{autor_id}", response_model=dict)
def actualizar_autor(autor_id: int, nombre: str, db: Session = Depends(get_db)):
    autor = db.query(Autor).get(autor_id)
    if not autor:
        raise HTTPException(status_code=404, detail="Autor no encontrado")
    
    autor.nombre = nombre
    db.commit()
    return {"mensaje": "Autor actualizado"}

# 10. Endpoints para libros
@app.post("/libros/", response_model=dict)
def crear_libro(titulo: str, autor_id: int, db: Session = Depends(get_db)):
    libro = Libro(titulo=titulo, autor_id=autor_id)
    db.add(libro)
    db.commit()
    db.refresh(libro)
    return {"id": libro.id, "titulo": libro.titulo, "mensaje": "Libro creado"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)