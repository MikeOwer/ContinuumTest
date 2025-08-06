from pydantic import BaseModel
from typing import Optional, List

class ProyectoBase(BaseModel):
    nombre: str
    ubicacion: str

class ProyectoCreate(ProyectoBase):
    pass

class Proyecto(ProyectoBase):
    id: int
    
    class Config:
        orm_mode = True

class CategoriaBase(BaseModel):
    nombre: str
    id_proyecto: int

class CategoriaCreate(CategoriaBase):
    pass

class Categoria(CategoriaBase):
    id: int
    
    class Config:
        orm_mode = True

class PartidaBase(BaseModel):
    nombre: str
    encargado: str
    id_categoria: int
    id_partida_padre: Optional[int] = None

class PartidaCreate(PartidaBase):
    pass

class Partida(PartidaBase):
    id: int
    
    class Config:
        orm_mode = True

class TrabajoBase(BaseModel):
    nombre: str
    encargado: str
    id_partida: int

class TrabajoCreate(TrabajoBase):
    pass

class Trabajo(TrabajoBase):
    id: int
    
    class Config:
        orm_mode = True

class VersionBase(BaseModel):
    transaction_id: int
    end_transaction_id: Optional[int]
    operation_type: int

class ProyectoVersion(VersionBase):
    id: int
    nombre: str
    ubicacion: str

class CategoriaVersion(VersionBase):
    id: int
    nombre: str
    id_proyecto: int

class PartidaVersion(VersionBase):
    id: int
    nombre: str
    encargado: str
    id_categoria: int
    id_partida_padre: Optional[int]

class TrabajoVersion(VersionBase):
    id: int
    nombre: str
    encargado: str
    id_partida: int

class ProyectoUpdate(ProyectoBase):
    pass

class CategoriaUpdate(CategoriaBase):
    pass

class PartidaUpdate(PartidaBase):
    pass

class TrabajoUpdate(TrabajoBase):
    pass