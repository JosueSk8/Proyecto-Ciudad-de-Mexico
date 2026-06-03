import numpy as np
from sklearn.neighbors import KNeighborsClassifier

class ClasificadorDeforestacion:
    def __init__(self, k_vecinos=5):
        # Inicializamos el modelo kNN
        self.modelo = KNeighborsClassifier(n_neighbors=k_vecinos)
        self.entrenado = False

    def calcular_ndvi(self, b04_red, b08_nir):
        # Sumamos un valor minúsculo (1e-10) para evitar dividir entre cero
        ndvi = (b08_nir - b04_red) / (b08_nir + b04_red + 1e-10)
        return ndvi

    def entrenar(self, datos_X, etiquetas_y):
        self.modelo.fit(datos_X, etiquetas_y)
        self.entrenado = True
        return "Modelo entrenado exitosamente"

    def predecir_bloque(self, b04, b08):
        if not self.entrenado:
            return "Error: El modelo requiere entrenamiento previo"
        
        ndvi = self.calcular_ndvi(b04, b08)
        vector_caracteristicas = np.array([[b04, b08, ndvi]])
        
        prediccion = self.modelo.predict(vector_caracteristicas)
        return int(prediccion[0])