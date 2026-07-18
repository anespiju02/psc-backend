# core/data_loader.py
import pandas as pd
import os
import random

# Define la ruta absoluta basándose en la ubicación del script actual
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Apunta a la carpeta data
DATA_PATH = os.path.join(BASE_DIR, "data", "Matriz Única de Monitoreo - Consolidado_v2.xlsx")

class DataLoader:
    def __init__(self, file_path: str = DATA_PATH):
        self.file_path = file_path
        self.cache_dashboard = {}
        self.df = self._load_and_preprocess()

    def _load_and_preprocess(self):
        if os.path.exists(self.file_path):
            df = pd.read_excel(self.file_path, sheet_name='CONSOLIDADO', header=2)
        else:
            df = pd.DataFrame([{"CUI": 2327639, "NOMBRE DEL PROYECTO": "MOCK", "DEPARTAMENTO": "CAJAMARCA", "ESTADO SSP": "PARALIZADO", "% AVANCE FINANCIERO ACUMULADO": 0.5, "% AVANCE DE OBRA REAL": 0.2, "COSTO DE INVERSIÓN": 100000, "ESTADO DE PARALIZACIÓN": "-"}])
        
        df['% AVANCE FINANCIERO ACUMULADO'] = pd.to_numeric(df['% AVANCE FINANCIERO ACUMULADO'], errors='coerce').fillna(0)
        df['% AVANCE DE OBRA REAL'] = pd.to_numeric(df['% AVANCE DE OBRA REAL'], errors='coerce').fillna(0)
        df['COSTO DE INVERSIÓN'] = pd.to_numeric(df['COSTO DE INVERSIÓN'], errors='coerce').fillna(0)
        
        df['Score_Riesgo'] = df.apply(self._calcular_score_estatico, axis=1)
        df['Semaforo'] = df['Score_Riesgo'].apply(self._obtener_semaforo_estatico)
        
        self._precompilar_cache_dashboard(df)
        return df

    def _calcular_score_estatico(self, row) -> int:
        score = 0
        desfase = row['% AVANCE FINANCIERO ACUMULADO'] - row['% AVANCE DE OBRA REAL']
        if desfase > 0.15: score += 25
        if row['ESTADO SSP'] == 'EN EJECUCIÓN' and row['% AVANCE DE OBRA REAL'] < 0.20: score += 20
        if pd.notna(row['ESTADO DE PARALIZACIÓN']) and row['ESTADO DE PARALIZACIÓN'] != '-': score += 35
        return min(score, 100)

    def _obtener_semaforo_estatico(self, score: int) -> str:
        if score > 80: return "ROJO"
        if score > 60: return "NARANJA"
        if score > 40: return "AMARILLO"
        return "VERDE"

   # core/data_loader.py
# ... (El inicio de tu archivo y los métodos de cálculo se mantienen exactamente igual)

    def _precompilar_cache_dashboard(self, df):
        # 1. Filtrar de inmediato por las dos regiones del caso de estudio
        df_filtrado = df[df['DEPARTAMENTO'].isin(['CAJAMARCA', 'LA LIBERTAD'])].copy()
        
        proyectos_en_riesgo = []
        cola_alertas_criticas = []
        criticos = 0
        intervenciones = 0
        
        coordenadas_base = {
            "CAJAMARCA": {"lat": -7.1638, "lng": -78.5003},
            "LA LIBERTAD": {"lat": -8.1160, "lng": -79.0300}
        }

        for _, row in df_filtrado.iterrows():
            score = int(row['Score_Riesgo'])
            semaforo = str(row['Semaforo'])
            
            # Contadores globales para los Widgets del KPI
            if score >= 81: criticos += 1
            if semaforo == "ROJO": intervenciones += 1
            
            # 🛑 OPTIMIZACIÓN CENTRAL: Si el proyecto está en VERDE, el PSC lo ignora y no lo envía a la red
            if semaforo == "VERDE":
                continue
                
            base_coord = coordenadas_base.get(str(row['DEPARTAMENTO']).upper(), {"lat": -9.19, "lng": -75.01})
            lat = base_coord["lat"] + random.uniform(-0.4, 0.4)
            lng = base_coord["lng"] + random.uniform(-0.4, 0.4)
            
            item_dto = {
                "cui": int(row['CUI']),
                "nombre": str(row['NOMBRE DEL PROYECTO']),
                "departamento": str(row['DEPARTAMENTO']),
                "estado_ssp": str(row['ESTADO SSP']),
                "score_riesgo": score,
                "semaforo": semaforo,
                "caso_analogo_cui": 0,
                "falla_historica": "-",
                "recomendacion": "-",
                "latitud": lat,
                "longitud": lng
            }
            
            # Esta lista ahora solo contendrá proyectos AMARILLOS, NARANJAS o ROJOS (Riesgo latente)
            proyectos_en_riesgo.append(item_dto)
            
            # La cola de alertas mantiene su exclusividad para el Top Crítico (Score 81 a 100)
            if score >= 81:
                cola_alertas_criticas.append(item_dto)
            
        # Ordenamos ambas listas por nivel de riesgo para consistencia visual
        proyectos_en_riesgo.sort(key=lambda x: x["score_riesgo"], reverse=True)
        cola_alertas_criticas.sort(key=lambda x: x["score_riesgo"], reverse=True)
        
        # Guardamos el payload ultra-ligero en memoria
        self.cache_dashboard = {
            "obras_riesgo_critico": criticos,
            "requieren_intervencion_inmediata": intervenciones,
            "proyectos": proyectos_en_riesgo, # 👈 De 3,714 filas a solo ~11 registros en la red
            "cola_alertas": cola_alertas_criticas
        }
        print(f"🚀 Caché Optimizada: payload reducido drásticamente. Alertas en riesgo listas para despacho.")

    def obtener_proyecto(self, cui: int):
        return self.df[self.df['CUI'] == cui]

    def obtener_casos_paralizados(self):
        return self.df[self.df['ESTADO SSP'] == 'PARALIZADO'].copy()