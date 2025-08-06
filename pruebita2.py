import os
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import (
    create_engine, Column, Integer, String, ForeignKey
)
from sqlalchemy.orm import sessionmaker, relationship, declarative_base, configure_mappers
from sqlalchemy_continuum import make_versioned, version_class, versioning_manager

# Activa el versionado
make_versioned(user_cls=None)

# Cadena de conexión PostgreSQL (defínela como variable de entorno)
# export DATABASE_URL="postgresql+psycopg2://miusuario:mipassword@localhost:5432/midb"
DATABASE_URL = 'postgresql://postgres:postgres@localhost:5432/fastapi_proyectos'
if not DATABASE_URL:
    raise RuntimeError("Define la variable de entorno DATABASE_URL con tu conexión a PostgreSQL")

# Configuración de SQLAlchemy
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# Definición de modelos versionados
type VersionedModel = object  # placeholder para tipos

class Autor(Base):
    __tablename__ = 'autor'
    __versioned__ = {}

    id = Column(Integer, primary_key=True)
    nombre = Column(String(100), nullable=False)
    libros = relationship('Libro', back_populates='autor')

class Libro(Base):
    __tablename__ = 'libro'
    __versioned__ = {}

    id = Column(Integer, primary_key=True)
    titulo = Column(String(200), nullable=False)
    autor_id = Column(Integer, ForeignKey('autor.id'), nullable=False)
    autor = relationship('Autor', back_populates='libros')

# Configura mappers tras definir modelos con versionado
configure_mappers()

# Crea tablas originales y tablas de versionado (transaction & changes)
Base.metadata.create_all(engine)
versioning_manager.transaction_cls.metadata.create_all(engine)
""" versioning_manager.activity_cls.metadata.create_all(engine) """

# Clases de versión para consultas
autor_version_cls = version_class(Autor)
libro_version_cls = version_class(Libro)

# Esquemas Pydantic
class AutorCreate(BaseModel):
    nombre: str

class AutorRead(BaseModel):
    id: int
    nombre: str

    class Config:
        orm_mode = True

class LibroCreate(BaseModel):
    titulo: str
    autor_id: int

class LibroRead(BaseModel):
    id: int
    titulo: str
    autor: AutorRead

    class Config:
        orm_mode = True

# Inicializa app FastAPI
app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Rutas para Autor
@app.post('/autores/', response_model=AutorRead)
def create_autor(a: AutorCreate, db=Depends(get_db)):
    autor = Autor(nombre=a.nombre)
    db.add(autor)
    db.commit()
    db.refresh(autor)
    return autor

@app.get('/autores/{autor_id}/versions/')
def get_autor_versions(autor_id: int, db=Depends(get_db)):
    versions = db.query(autor_version_cls).filter_by(id=autor_id).all()
    return [{ 'tx_id': v.transaction_id, 'nombre': v.nombre } for v in versions]

# Rutas para Libro
@app.post('/libros/', response_model=LibroRead)
def create_libro(l: LibroCreate, db=Depends(get_db)):
    autor = db.get(Autor, l.autor_id)
    if not autor:
        raise HTTPException(status_code=404, detail="Autor no encontrado")
    libro = Libro(titulo=l.titulo, autor=autor)
    db.add(libro)
    db.commit()
    db.refresh(libro)
    return libro

@app.get('/libros/{libro_id}/versions/')
def get_libro_versions(libro_id: int, db=Depends(get_db)):
    versions = db.query(libro_version_cls).filter_by(id=libro_id).all()
    return [{ 'tx_id': v.transaction_id, 'titulo': v.titulo, 'autor_id': v.autor_id } for v in versions]

# Endpoints de actualización para generar nuevas versiones
@app.put('/autores/{autor_id}/')
def update_autor(autor_id: int, a: AutorCreate, db=Depends(get_db)):
    autor = db.get(Autor, autor_id)
    if not autor:
        raise HTTPException(status_code=404, detail="Autor no encontrado")
    autor.nombre = a.nombre
    db.commit()
    return { 'ok': True }

@app.put('/libros/{libro_id}/')
def update_libro(libro_id: int, l: LibroCreate, db=Depends(get_db)):
    libro = db.get(Libro, libro_id)
    if not libro:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    libro.titulo = l.titulo
    libro.autor_id = l.autor_id
    db.commit()
    return { 'ok': True }
