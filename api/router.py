
import os
from fastapi import APIRouter, HTTPException
import pandas as pd
from api.schemas import ProyectoRequest, RespuestaPSC, ResumenDashboard
from core.data_loader import DataLoader
from core.cbr_engine import CBREngine

router = APIRouter(prefix="/api/psc", tags=["Evolución Cognitiva"])

ESTADO_DE_PARALIZACION = "ESTADO DE PARALIZACIÓN"

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 2. Construimos la ruta absoluta apuntando al nombre oficial de tu archivo Excel
DATA_PATH = os.path.join(BASE_DIR, "data", "Matriz Única de Monitoreo - Consolidado_v2.xlsx")

from core.data_loader import DataLoader
from core.cbr_engine import CBREngine

loader = DataLoader(DATA_PATH)
cbr_engine = CBREngine(loader.obtener_casos_paralizados())

@router.get("/dashboard-consolidado", response_model=ResumenDashboard)
def obtener_dashboard_consolidado():
    # RETORNO INSTANTÁNEO: Consume la variable guardada en la RAM al preprocesar
    return loader.cache_dashboard

@router.post(
    "/evaluar-especifico",
    response_model=RespuestaPSC,
    responses={404: {"description": "Proyecto no hallado."}},
)
def evaluar_especifico(item: ProyectoRequest):
    proyecto = loader.obtener_proyecto(item.cui)
    if proyecto.empty:
        raise HTTPException(status_code=404, detail="Proyecto no hallado.")

    row = proyecto.iloc[0]
    
    # Llamadas a funciones especializadas sencillas
    desglose, score_final = _calcular_desglose_y_score(row)
    semaforo = _determinar_semaforo(score_final)
    caso_cui, falla, rec = _obtener_recomendacion_cbr(proyecto, score_final)

    return RespuestaPSC(
        cui=int(row['CUI']),
        nombre=str(row['NOMBRE DEL PROYECTO']),
        departamento=str(row['DEPARTAMENTO']),
        estado_ssp=str(row['ESTADO SSP']),
        score_riesgo=score_final,
        semaforo=semaforo,
        caso_analogo_cui=caso_cui,
        falla_historica=falla,
        recomendacion=rec,
        latitud=-7.16,
        longitud=-78.50,
        desglose_score=desglose
    )

def _calcular_desglose_y_score(row: pd.Series) -> tuple[list[dict], int]:
    """Evalúa las reglas heurísticas y retorna el desglose y el score acumulado."""
    desglose = []
    score_calculado = 0

    # Criterio 1: Desfase Físico-Financiero
    desfase = row['% AVANCE FINANCIERO ACUMULADO'] - row['% AVANCE DE OBRA REAL']
    if desfase > 0.15:
        puntos = 25
        desglose.append({
            "criterio": f"Desfase Financiero vs Físico ({(desfase*100):.1f}% > 15%)",
            "puntos": puntos,
            "cumple": True
        })
        score_calculado += puntos

    # Criterio 2: Avance Físico Lento
    es_ejecucion = str(row['ESTADO SSP']).strip().upper() == 'EN EJECUCIÓN'
    if es_ejecucion and row['% AVANCE DE OBRA REAL'] < 0.20:
        puntos = 20
        desglose.append({
            "criterio": f"Avance físico crítico en fase de ejecución ({(row['% AVANCE DE OBRA REAL']*100):.1f}% < 20%)",
            "puntos": puntos,
            "cumple": True
        })
        score_calculado += puntos

    # Criterio 3: Paralización
    estado_p = str(row[ESTADO_DE_PARALIZACION]).strip()
    if pd.notna(row[ESTADO_DE_PARALIZACION]) and estado_p not in ('-', 'nan'):
        puntos = 35
        desglose.append({
            "criterio": f"Causal de Paralización activa: {estado_p}",
            "puntos": puntos,
            "cumple": True
        })
        score_calculado += puntos

    return desglose, min(score_calculado, 100)


def _determinar_semaforo(score: int) -> str:
    """Mapea el score acumulado a su color de semáforo correspondiente."""
    if score >= 80: return "ROJO"
    if score >= 60: return "NARANJA"
    if score >= 40: return "AMARILLO"
    return "VERDE"


def _obtener_recomendacion_cbr(proyecto: pd.DataFrame, score: int) -> tuple[int, str, str]:
    """Consulta el motor KNN solo si el score supera el umbral crítico."""
    if score <= 40:
        return 0, "Ninguno", "Mantener monitoreo regular del cronograma."

    vector = proyecto[cbr_engine.features].values
    caso_recuperado = cbr_engine.recuperar_caso_similar(vector)
    
    if caso_recuperado is None:
        return 0, "Ninguno", "Mantener monitoreo regular del cronograma."

    caso_cui = int(caso_recuperado['CUI'])
    falla = str(caso_recuperado.get('ESTADO DE PARALIZACIÓN', 'Inconsistencias en Expediente Técnico'))
    
    es_predio = "TERRENO" in falla.upper() or "SOCIAL" in falla.upper()
    rec = ("Recomendación Analógica: Activar de inmediato al Equipo Legal de Saneamiento Físico de Predios."
           if es_predio else
           "Recomendación Analógica: Ordenar peritaje técnico de ingeniería civil por inconsistencias en el Expediente.")

    return caso_cui, falla, rec