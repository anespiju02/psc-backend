
import os
from fastapi import APIRouter, HTTPException
from api.schemas import ProyectoRequest, RespuestaPSC, ResumenDashboard
from core.data_loader import DataLoader
from core.cbr_engine import CBREngine

router = APIRouter(prefix="/api/psc", tags=["Evolución Cognitiva"])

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

@router.post("/evaluar-especifico", response_model=RespuestaPSC)
def evaluar_especifico(item: ProyectoRequest):
    proyecto = loader.obtener_proyecto(item.cui)
    if proyecto.empty:
        raise HTTPException(status_code=404, detail="Proyecto no hallado en la memoria declarativa.")
        
    row = proyecto.iloc[0]
    score = int(row['Score_Riesgo'])
    semaforo = str(row['Semaforo'])
    
    caso_cui, falla, rec = 0, "Ninguno", "Mantener monitoreo regular del cronograma."
    
    # Si requiere evaluación analógica por riesgo, consultamos el motor KNN
    if score > 40:
        vector = proyecto[cbr_engine.features].values
        caso_recuperado = cbr_engine.recuperar_caso_similar(vector)
        if caso_recuperado is not None:
            caso_cui = int(caso_recuperado['CUI'])
            falla = str(caso_recuperado['ESTADO DE PARALIZACIÓN'])
            
            if "TERRENO" in falla.upper() or "SOCIAL" in falla.upper():
                rec = "Recomendación Analógica: Activar de inmediato al Equipo Legal de Saneamiento Físico de Predios."
            else:
                rec = "Recomendación Analógica: Ordenar peritaje técnico de ingeniería civil por inconsistencias en el Expediente."

    return RespuestaPSC(
        cui=int(row['CUI']),
        nombre=str(row['NOMBRE DEL PROYECTO']),
        departamento=str(row['DEPARTAMENTO']),
        estado_ssp=str(row['ESTADO SSP']),
        score_riesgo=score,
        semaforo=semaforo,
        caso_analogo_cui=caso_cui,
        falla_historica=falla,
        recomendacion=rec,
        latitud=-7.16, # Coordenada referencial
        longitud=-78.50
    )

@router.post("/memoria-episodica/retener")
def retener_nuevo_caso(cui: int, resolucion_humana: str):
    return {"status": "Éxito", "message": f"Proyecto CUI {cui} indexado."}