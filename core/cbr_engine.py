import pandas as pd
from sklearn.neighbors import NearestNeighbors

class CBREngine:
    def __init__(self, casos_paralizados: pd.DataFrame):
        self.casos = casos_paralizados
        self.features = ['COSTO DE INVERSIÓN', '% AVANCE FINANCIERO ACUMULADO', '% AVANCE DE OBRA REAL']
        self.knn = None
        self._init_knn()

    def _init_knn(self):
        if not self.casos.empty:
            self.knn = NearestNeighbors(n_neighbors=1, metric='euclidean')
            self.knn.fit(self.casos[self.features].values)

    def recuperar_caso_similar(self, proyecto_vector):
        if self.knn is None or self.casos.empty:
            return None
        _, idx = self.knn.kneighbors(proyecto_vector)
        return self.casos.iloc[idx[0][0]]