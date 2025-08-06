from sqlalchemy import Column, Integer, String, ForeignKey, Text
from sqlalchemy.orm import relationship
from .database import Base
from sqlalchemy_continuum import version_class
from sqlalchemy_continuum.manager import VersioningManager
""" versioning_manager = VersioningManager() """
from sqlalchemy_continuum import make_versioned

class Proyecto(Base):
    __tablename__ = 'proyecto'
    __versioned__ = {}
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    ubicacion = Column(String(100))
    
    categorias = relationship("Categoria", back_populates="proyecto")

class Categoria(Base):
    __tablename__ = 'categoria'
    __versioned__ = {}
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    id_proyecto = Column(Integer, ForeignKey('proyecto.id'))
    
    proyecto = relationship("Proyecto", back_populates="categorias")
    partidas = relationship("Partida", back_populates="categoria")

class Partida(Base):
    __tablename__ = 'partida'
    __versioned__ = {}
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    encargado = Column(String(100))
    id_categoria = Column(Integer, ForeignKey('categoria.id'))
    id_partida_padre = Column(Integer, ForeignKey('partida.id'), nullable=True)
    
    categoria = relationship("Categoria", back_populates="partidas")
    trabajos = relationship("Trabajo", back_populates="partida")
    sub_partidas = relationship("Partida", back_populates="partida_padre")
    partida_padre = relationship("Partida", remote_side=[id], back_populates="sub_partidas")

class Trabajo(Base):
    __tablename__ = 'trabajo'
    __versioned__ = {}
    
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    encargado = Column(String(100))
    id_partida = Column(Integer, ForeignKey('partida.id'))
    
    partida = relationship("Partida", back_populates="trabajos")

# Crear clases de versión para todos los modelos versionados
ProyectoVersion = version_class(Proyecto)
CategoriaVersion = version_class(Categoria)
PartidaVersion = version_class(Partida)
TrabajoVersion = version_class(Trabajo)