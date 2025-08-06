from sqlalchemy.orm import Session
from sqlalchemy_continuum import versioning_manager
from . import models, schemas
from typing import List

def create_proyecto(db: Session, proyecto: schemas.ProyectoCreate):
    db_proyecto = models.Proyecto(**proyecto.dict())
    db.add(db_proyecto)
    db.commit()
    db.refresh(db_proyecto)
    return db_proyecto

def get_proyecto(db: Session, proyecto_id: int):
    return db.query(models.Proyecto).filter(models.Proyecto.id == proyecto_id).first()

def create_categoria(db: Session, categoria: schemas.CategoriaCreate):
    db_categoria = models.Categoria(**categoria.dict())
    db.add(db_categoria)
    db.commit()
    db.refresh(db_categoria)
    return db_categoria

def create_partida(db: Session, partida: schemas.PartidaCreate):
    db_partida = models.Partida(**partida.dict())
    db.add(db_partida)
    db.commit()
    db.refresh(db_partida)
    return db_partida

def create_trabajo(db: Session, trabajo: schemas.TrabajoCreate):
    db_trabajo = models.Trabajo(**trabajo.dict())
    db.add(db_trabajo)
    db.commit()
    db.refresh(db_trabajo)
    return db_trabajo

# Funciones para el versionado
def get_proyecto_versions(db: Session, proyecto_id: int):
    proyecto_versions = (
        db.query(models.ProyectoVersion)
        .filter(models.ProyectoVersion.id == proyecto_id)
        .order_by(models.ProyectoVersion.transaction_id.desc())
        .all()
    )
    return proyecto_versions

def get_last_changes(db: Session):
    # Obtener los últimos cambios de cada tabla
    last_changes = {
        'proyectos': db.query(models.ProyectoVersion).order_by(models.ProyectoVersion.transaction_id.desc()).limit(3).all(),
        'categorias': db.query(models.CategoriaVersion).order_by(models.CategoriaVersion.transaction_id.desc()).limit(3).all(),
        'partidas': db.query(models.PartidaVersion).order_by(models.PartidaVersion.transaction_id.desc()).limit(3).all(),
        'trabajos': db.query(models.TrabajoVersion).order_by(models.TrabajoVersion.transaction_id.desc()).limit(3).all(),
    }
    return last_changes

def has_partida_changes_for_proyecto(db: Session, proyecto_id: int):
    # Verificar si alguna partida del proyecto ha tenido cambios
    proyecto = get_proyecto(db, proyecto_id)
    if not proyecto:
        return False
    
    # Obtener todas las categorías del proyecto
    categorias_ids = [c.id for c in proyecto.categorias]
    
    # Verificar cambios en partidas de estas categorías
    partida_changes = (
        db.query(models.PartidaVersion)
        .filter(models.PartidaVersion.id_categoria.in_(categorias_ids))
        .first()
    )
    
    return partida_changes is not None

def get_trabajos_completos(db: Session, partida_id: int):
    # Obtener todos los trabajos de una partida y sus subpartidas
    partida = db.query(models.Partida).filter(models.Partida.id == partida_id).first()
    if not partida:
        return []
    
    trabajos = []
    
    # Trabajos directos de la partida
    trabajos.extend(partida.trabajos)
    
    # Trabajos de subpartidas recursivamente
    for subpartida in partida.sub_partidas:
        trabajos.extend(get_trabajos_completos(db, subpartida.id))
    
    return trabajos

def update_proyecto(db: Session, proyecto_id: int, proyecto_update: schemas.ProyectoBase):
    db_proyecto = db.query(models.Proyecto).filter(models.Proyecto.id == proyecto_id).first()
    if not db_proyecto:
        return None
    
    for key, value in proyecto_update.dict().items():
        setattr(db_proyecto, key, value)
    
    db.commit()
    db.refresh(db_proyecto)
    return db_proyecto

def update_categoria(db: Session, categoria_id: int, categoria_update: schemas.CategoriaBase):
    db_categoria = db.query(models.Categoria).filter(models.Categoria.id == categoria_id).first()
    if not db_categoria:
        return None
    
    for key, value in categoria_update.dict().items():
        setattr(db_categoria, key, value)
    
    db.commit()
    db.refresh(db_categoria)
    return db_categoria

def update_partida(db: Session, partida_id: int, partida_update: schemas.PartidaBase):
    db_partida = db.query(models.Partida).filter(models.Partida.id == partida_id).first()
    if not db_partida:
        return None
    
    for key, value in partida_update.dict().items():
        setattr(db_partida, key, value)
    
    db.commit()
    db.refresh(db_partida)
    return db_partida

def update_trabajo(db: Session, trabajo_id: int, trabajo_update: schemas.TrabajoBase):
    db_trabajo = db.query(models.Trabajo).filter(models.Trabajo.id == trabajo_id).first()
    if not db_trabajo:
        return None
    
    for key, value in trabajo_update.dict().items():
        setattr(db_trabajo, key, value)
    
    db.commit()
    db.refresh(db_trabajo)
    return db_trabajo