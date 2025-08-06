from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from app import models, schemas, crud
from app.database import SessionLocal, engine, Base
from sqlalchemy_continuum import versioning_manager

app = FastAPI()

# Crear tablas
Base.metadata.create_all(bind=engine)
versioning_manager.transaction_cls.metadata.create_all(engine)

#versioning_manager.init(Base) 

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/proyectos/", response_model=schemas.Proyecto)
def crear_proyecto(proyecto: schemas.ProyectoCreate, db: Session = Depends(get_db)):
    return crud.create_proyecto(db=db, proyecto=proyecto)

@app.post("/categorias/", response_model=schemas.Categoria)
def crear_categoria(categoria: schemas.CategoriaCreate, db: Session = Depends(get_db)):
    return crud.create_categoria(db=db, categoria=categoria)

@app.post("/partidas/", response_model=schemas.Partida)
def crear_partida(partida: schemas.PartidaCreate, db: Session = Depends(get_db)):
    return crud.create_partida(db=db, partida=partida)

@app.post("/trabajos/", response_model=schemas.Trabajo)
def crear_trabajo(trabajo: schemas.TrabajoCreate, db: Session = Depends(get_db)):
    return crud.create_trabajo(db=db, trabajo=trabajo)

@app.get("/proyectos/{proyecto_id}/versions", response_model=List[schemas.ProyectoVersion])
def obtener_versiones_proyecto(proyecto_id: int, db: Session = Depends(get_db)):
    return crud.get_proyecto_versions(db=db, proyecto_id=proyecto_id)

@app.get("/last-changes/")
def obtener_ultimos_cambios(db: Session = Depends(get_db)):
    return crud.get_last_changes(db=db)

@app.get("/proyectos/{proyecto_id}/has-partida-changes")
def verificar_cambios_partidas(proyecto_id: int, db: Session = Depends(get_db)):
    return {"has_changes": crud.has_partida_changes_for_proyecto(db=db, proyecto_id=proyecto_id)}

@app.get("/partidas/{partida_id}/trabajos-completos", response_model=List[schemas.Trabajo])
def obtener_trabajos_completos(partida_id: int, db: Session = Depends(get_db)):
    return crud.get_trabajos_completos(db=db, partida_id=partida_id)

@app.put("/proyectos/{proyecto_id}", response_model=schemas.Proyecto)
def actualizar_proyecto(
    proyecto_id: int, 
    proyecto: schemas.ProyectoUpdate, 
    db: Session = Depends(get_db)
):
    db_proyecto = crud.update_proyecto(db=db, proyecto_id=proyecto_id, proyecto_update=proyecto)
    if db_proyecto is None:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    return db_proyecto

@app.put("/categorias/{categoria_id}", response_model=schemas.Categoria)
def actualizar_categoria(
    categoria_id: int, 
    categoria: schemas.CategoriaUpdate, 
    db: Session = Depends(get_db)
):
    db_categoria = crud.update_categoria(db=db, categoria_id=categoria_id, categoria_update=categoria)
    if db_categoria is None:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    return db_categoria

@app.put("/partidas/{partida_id}", response_model=schemas.Partida)
def actualizar_partida(
    partida_id: int, 
    partida: schemas.PartidaUpdate, 
    db: Session = Depends(get_db)
):
    db_partida = crud.update_partida(db=db, partida_id=partida_id, partida_update=partida)
    if db_partida is None:
        raise HTTPException(status_code=404, detail="Partida no encontrada")
    return db_partida

@app.put("/trabajos/{trabajo_id}", response_model=schemas.Trabajo)
def actualizar_trabajo(
    trabajo_id: int, 
    trabajo: schemas.TrabajoUpdate, 
    db: Session = Depends(get_db)
):
    db_trabajo = crud.update_trabajo(db=db, trabajo_id=trabajo_id, trabajo_update=trabajo)
    if db_trabajo is None:
        raise HTTPException(status_code=404, detail="Trabajo no encontrado")
    return db_trabajo