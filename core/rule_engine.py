import pandas as pd

class RuleEngine:
    @staticmethod
    def evaluar_score(row: pd.Series) -> int:
        score = 0
        desfase = row['% AVANCE FINANCIERO ACUMULADO'] - row['% AVANCE DE OBRA REAL']
        
        # Heurística 1: Desbalance financiero
        if desfase > 0.15: 
            score += 25
        # Heurística 2: Inercia física crítica
        if row['ESTADO SSP'] == 'EN EJECUCIÓN' and row['% AVANCE DE OBRA REAL'] < 0.20: 
            score += 20
        # Heurística 3: Evidencia de fallas previas
        if pd.notna(row['ESTADO DE PARALIZACIÓN']) and row['ESTADO DE PARALIZACIÓN'] != '-': 
            score += 35
            
        return min(score, 100)

    @staticmethod
    def obtener_semaforo(score: int) -> str:
        if score > 80: return "ROJO"
        if score > 60: return "NARANJA"
        if score > 40: return "AMARILLO"
        return "VERDE"