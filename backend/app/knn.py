import ee
import numpy as np
from sklearn.neighbors import KNeighborsClassifier

class ClasificadorDeforestacion:
    def __init__(self, alcaldia, anio_base=2016, anio_actual=2024, k_vecinos=5):
        self.alcaldia = alcaldia
        self.anio_base = anio_base
        self.anio_actual = anio_actual
        
        # Inicializamos tu modelo KNN original
        self.modelo = KNeighborsClassifier(n_neighbors=k_vecinos)
        self.entrenado = False
        
        # Coordenadas de los centros de las alcaldías para delimitar búsquedas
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

    def calcular_ndvi(self, b04_red, b08_nir):
        return (b08_nir - b04_red) / (b08_nir + b04_red + 1e-10)

    def descargar_imagen_satelital(self, anio):
        """Descarga las bandas multiespectrales de Sentinel-2 para el área de estudio"""
        lat, lon = self.centroides.get(self.alcaldia, (19.43, -99.13))
        area_estudio = ee.Geometry.Point([lon, lat]).buffer(4000)

        coleccion = (ee.ImageCollection('COPERNICUS/S2_HARMONIZED')
                     .filterBounds(area_estudio)
                     .filterDate(f'{anio}-01-01', f'{anio}-12-31')
                     .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 15)))

        imagen_limpia = coleccion.median().clip(area_estudio)
        
        # Calculamos el NDVI directamente en la imagen de Earth Engine
        b4 = imagen_limpia.select('B4')
        b8 = imagen_limpia.select('B8')
        ndvi = (b8.subtract(b4)).divide(b8.add(b4).add(1e-10)).rename('NDVI')
        
        # Devolvemos la imagen con las 3 características que usará el KNN
        return imagen_limpia.select(['B4', 'B8']).addBands(ndvi), area_estudio

    def generar_datos_entrenamiento(self, anio):
        """Descarga una imagen global de la CDMX y recolecta firmas espectrales seguras"""
        print("📥 Descargando imagen global para extraer firmas espectrales de entrenamiento...")
        
        # 1. Definimos un punto central para abarcar TODA la CDMX (radio de 30km)
        centro_cdmx = ee.Geometry.Point([-99.13, 19.35]).buffer(30000)
        
        # 2. Descargamos la imagen global de ese año
        coleccion = (ee.ImageCollection('COPERNICUS/S2_HARMONIZED')
                     .filterBounds(centro_cdmx)
                     .filterDate(f'{anio}-01-01', f'{anio}-12-31')
                     .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 15)))
        
        imagen_global = coleccion.median().clip(centro_cdmx)
        
        # Calculamos NDVI
        b4 = imagen_global.select('B4')
        b8 = imagen_global.select('B8')
        ndvi = (b8.subtract(b4)).divide(b8.add(b4).add(1e-10)).rename('NDVI')
        imagen_entrenamiento = imagen_global.select(['B4', 'B8']).addBands(ndvi)

        # 3. Muestreamos nuestras regiones fijas
        regiones = [
            {"geom": ee.Geometry.Rectangle([-99.28, 19.18, -99.24, 19.22]), "clase": 0}, # Bosque
            {"geom": ee.Geometry.Rectangle([-99.32, 19.28, -99.29, 19.31]), "clase": 0}, # Bosque
            {"geom": ee.Geometry.Rectangle([-99.15, 19.42, -99.12, 19.44]), "clase": 1}, # Urbano
            {"geom": ee.Geometry.Rectangle([-99.21, 19.43, -99.18, 19.45]), "clase": 1}, # Urbano
            {"geom": ee.Geometry.Rectangle([-99.11, 19.26, -99.09, 19.28]), "clase": 2}  # Agua
        ]
        
        X_lista, y_lista = [], []
        for region in regiones:
            muestras = imagen_entrenamiento.sample(
                region=region["geom"], scale=10, numPixels=100, geometries=False
            ).getInfo()
            
            for feature in muestras.get('features', []):
                props = feature['properties']
                if 'B4' in props and 'B8' in props and 'NDVI' in props:
                    X_lista.append([props['B4'], props['B8'], props['NDVI']])
                    y_lista.append(region["clase"])
                    
        return np.array(X_lista), np.array(y_lista)
    

    def entrenar(self, datos_X, etiquetas_y):
        if len(datos_X) == 0:
            raise ValueError("No hay datos suficientes para entrenar el modelo.")
        self.modelo.fit(datos_X, etiquetas_y)
        self.entrenado = True
        print(f"🤖 ¡Modelo KNN entrenado exitosamente con {len(datos_X)} píxeles reales!")

    # Mantenemos de momento tus funciones puente estructurales intactas para React
    def calcular_estadisticas(self):
        print(f"🔍 Evaluando cambios reales en {self.alcaldia} (2016 vs 2024)...")
        
        # 1. Obtenemos las imágenes locales de la alcaldía para ambos años
        img_16, area = self.descargar_imagen_satelital(self.anio_base)
        img_24, _ = self.descargar_imagen_satelital(self.anio_actual)

        # 2. Generamos 2000 puntos aleatorios para representar toda la zona
        puntos = ee.FeatureCollection.randomPoints(area, 2000, seed=42)

        # 3. Extraemos los valores de luz de esos mismos puntos en ambos años
        print("⏳ Muestreando pixeles de 2016...")
        muestra_16 = img_16.sampleRegions(collection=puntos, scale=10, geometries=True).getInfo()
        print("⏳ Muestreando pixeles de 2024...")
        muestra_24 = img_24.sampleRegions(collection=puntos, scale=10, geometries=True).getInfo()

        # Alineamos los datos por sus coordenadas exactas
        datos_16 = {tuple(f['geometry']['coordinates']): f['properties'] for f in muestra_16.get('features', []) if 'B4' in f['properties']}
        datos_24 = {tuple(f['geometry']['coordinates']): f['properties'] for f in muestra_24.get('features', []) if 'B4' in f['properties']}

        conteo_16 = {0: 0, 1: 0, 2: 0} # 0: Bosque, 1: Urbano, 2: Agua
        conteo_24 = {0: 0, 1: 0, 2: 0}
        puntos_perdida = []

        coords_comunes = set(datos_16.keys()).intersection(set(datos_24.keys()))

        # 4. APLICAMOS ALGORITMO KNN
        for coords in coords_comunes:
            p16 = datos_16[coords]
            p24 = datos_24[coords]

            # Tu modelo matemático decide qué cobertura es
            pred_16 = self.modelo.predict([[p16['B4'], p16['B8'], p16['NDVI']]])[0]
            pred_24 = self.modelo.predict([[p24['B4'], p24['B8'], p24['NDVI']]])[0]

            conteo_16[pred_16] += 1
            conteo_24[pred_24] += 1

            # Detectamos DEFORESTACIÓN: Si en 2016 era bosque (0) y en 2024 es urbano (1)
            if pred_16 == 0 and pred_24 != 0:
                puntos_perdida.append({
                    "lat": coords[1], "lon": coords[0],
                    "clase_base": "bosque",
                    "clase_actual": "urbano" if pred_24 == 1 else "agua",
                    "NDVI_base": p16['NDVI'], "NDVI_actual": p24['NDVI']
                })

        # Guardamos los puntos en memoria para que la ruta de React los dibuje en el mapa
        self.puntos_perdida_cache = puntos_perdida

        # 5. Calculamos las hectáreas reales (Nuestro recorte circular tiene ~5026 ha)
        total_puntos_evaluados = len(coords_comunes)
        if total_puntos_evaluados == 0: total_puntos_evaluados = 1
        factor_ha = 5026.0 / total_puntos_evaluados

        ha_bosque_16 = conteo_16.get(0, 0) * factor_ha
        ha_bosque_24 = conteo_24.get(0, 0) * factor_ha

        # Retornamos la estructura que tu frontend ya conoce
        return {
            "base": {
                "ha_bosque": ha_bosque_16, "ha_deforestado": 0.0,
                "ha_urbano": conteo_16.get(1, 0) * factor_ha, "ha_pastizal": 0.0,
                "ha_agua": conteo_16.get(2, 0) * factor_ha, "ha_suelo_desnudo": 0.0,
                "total_ha": 5026.0
            },
            "actual": {
                "ha_bosque": ha_bosque_24, 
                "ha_deforestado": ha_bosque_16 - ha_bosque_24 if ha_bosque_16 > ha_bosque_24 else 0,
                "ha_urbano": conteo_24.get(1, 0) * factor_ha, "ha_pastizal": 0.0,
                "ha_agua": conteo_24.get(2, 0) * factor_ha, "ha_suelo_desnudo": 0.0,
                "total_ha": 5026.0
            },
            "delta_ha": ha_bosque_24 - ha_bosque_16,
            "delta_pct": ((ha_bosque_24 - ha_bosque_16) / ha_bosque_16 * 100) if ha_bosque_16 > 0 else 0,
            "png_comparativa_url": None
        }

    def obtener_puntos_perdida(self):
        # React llamará a esta función para dibujar los círculos rojos
        if hasattr(self, 'puntos_perdida_cache'):
            return self.puntos_perdida_cache
        return []

    def obtener_puntos_perdida(self):
        import random
        centro = self.centroides.get(self.alcaldia, (19.43, -99.13))
        puntos = []
        clases_posibles = ["urbano", "pastizal", "suelo_desnudo", "agua"]
        random.seed(len(self.alcaldia)) 
        for _ in range(120):
            puntos.append({
                "lat": centro[0] + random.uniform(-0.04, 0.04), "lon": centro[1] + random.uniform(-0.04, 0.04),
                "clase_base": "bosque", "clase_actual": random.choice(clases_posibles),
                "NDVI_base": random.uniform(0.65, 0.85), "NDVI_actual": random.uniform(0.10, 0.35)
            })
        return puntos