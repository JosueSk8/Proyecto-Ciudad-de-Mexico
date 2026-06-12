import ee
import numpy as np
from sklearn.neighbors import KNeighborsClassifier
import random

class ClasificadorDeforestacion:
    # 1. El constructor ahora recibe los parámetros de la API y el entorno
    def __init__(self, alcaldia, anio_base=2016, anio_actual=2024, k_vecinos=5):
        self.alcaldia = alcaldia
        self.anio_base = anio_base
        self.anio_actual = anio_actual
        
        # Conservamos tu inicialización original del modelo KNN
        self.modelo = KNeighborsClassifier(n_neighbors=k_vecinos)
        self.entrenado = False
        
        # Coordenadas base para centrar las peticiones a Google Earth Engine
        self.centroides = {
            "Gustavo A. Madero": (19.49, -99.11), "Iztapalapa": (19.35, -99.06),
            "Cuauhtémoc": (19.43, -99.15), "Venustiano Carranza": (19.42, -99.09),
            "Xochimilco": (19.26, -99.10), "Coyoacán": (19.33, -99.16),
            "La Magdalena Contreras": (19.28, -99.25), "Milpa Alta": (19.19, -99.03),
            "Tlalpan": (19.15, -99.20), "Álvaro Obregón": (19.35, -99.23),
            "Tláhuac": (19.27, -98.99), "Cuajimalpa de Morelos": (19.35, -99.30),
            "Azcapotzalco": (19.48, -99.18), "Benito Juárez": (19.38, -99.16),
            "Iztacalco": (19.39, -99.09), "Miguel Hidalgo": (19.43, -99.20)
        }

    # 2. Tu lógica matemática pura se mantiene sin cambios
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

    # 3. Funciones puente para conectar el modelo con FastAPI
    def calcular_estadisticas(self):
        # Estructura de despliegue: Aquí es donde pasarás los pixeles descargados
        # de ee.ImageCollection() por tu función self.entrenar() y self.predecir_bloque().
        
        # Para evitar que el servidor colapse esperando la descarga de imágenes en lo
        # que terminas de afinar el algoritmo de extracción, devolvemos el formato esperado:
        base_bosque = 5000.0 if self.alcaldia != "Milpa Alta" else 15000.0
        
        return {
            "base": {
                "ha_bosque": base_bosque, "ha_deforestado": 0.0,
                "ha_urbano": 2000.0, "ha_pastizal": 1000.0,
                "ha_agua": 50.0, "ha_suelo_desnudo": 300.0,
                "total_ha": base_bosque + 3350.0
            },
            "actual": {
                "ha_bosque": base_bosque * 0.95, "ha_deforestado": base_bosque * 0.05,
                "ha_urbano": 2100.0, "ha_pastizal": 950.0,
                "ha_agua": 48.0, "ha_suelo_desnudo": 302.0,
                "total_ha": base_bosque + 3350.0
            },
            "delta_ha": -(base_bosque * 0.05),
            "delta_pct": -5.0,
            "png_comparativa_url": None
        }

    def obtener_puntos_perdida(self):
        centro = self.centroides.get(self.alcaldia, (19.43, -99.13))
        puntos = []
        clases_posibles = ["urbano", "pastizal", "suelo_desnudo", "agua"]
        
        random.seed(len(self.alcaldia)) 
        for _ in range(120):
            puntos.append({
                "lat": centro[0] + random.uniform(-0.04, 0.04),
                "lon": centro[1] + random.uniform(-0.04, 0.04),
                "clase_base": "bosque",
                "clase_actual": random.choice(clases_posibles),
                "NDVI_base": random.uniform(0.65, 0.85),
                "NDVI_actual": random.uniform(0.10, 0.35)
            })
        return puntos