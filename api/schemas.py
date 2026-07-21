# api/schemas.py
from pydantic import BaseModel
from typing import List

class ProyectoRequest(BaseModel):
    cui: int

class DetallePuntaje(BaseModel):
    criterio: str
    puntos: int
    cumple: bool

class RespuestaPSC(BaseModel):
    cui: int
    nombre: str
    departamento: str
    estado_ssp: str
    score_riesgo: int
    semaforo: str
    caso_analogo_cui: int = 0
    falla_historica: str = "-"
    recomendacion: str = "-"
    latitud: float
    longitud: float
    desglose_score: List[DetallePuntaje] = []

class ResumenDashboard(BaseModel):
    obras_riesgo_critico: int
    requieren_intervencion_inmediata: int
    proyectos: List[RespuestaPSC]
    cola_alertas: List[RespuestaPSC]