import ee
import traceback
from fastapi import APIRouter, HTTPException
from app.knn import ClasificadorDeforestacion

router = APIRouter()

try:
    ee.Initialize(project='cdmx-verde-sistema')
except Exception as e:
    print("Advertencia: No se pudo inicializar Earth Engine.", e)

@router.get("/comparativa")
def get_comparativa(alcaldia: str):
    try:
        clasificador = ClasificadorDeforestacion(alcaldia=alcaldia, anio_base=2016, anio_actual=2024)
        
        # 1. Descargamos la imagen base con sus bandas y el NDVI incorporado
        imagen_base, area = clasificador.descargar_imagen_satelital(2016)
        
        # 2. Extraemos las firmas espectrales de los polígonos de control
        #X_train, y_train = clasificador.generar_datos_entrenamiento(imagen_base)
        X_train, y_train = clasificador.generar_datos_entrenamiento(2016)
        
        # 3. Entrenamos el clasificador de Scikit-Learn en tiempo real con datos de Google
        print("\n" + "="*50)
        clasificador.entrenar(X_train, y_train)
        print("="*50 + "\n")

        # Devolvemos los resultados esperados por el frontend
        resultados = clasificador.calcular_estadisticas() 
        
        return {
            "alcaldia": alcaldia,
            "base": resultados["base"],
            "actual": resultados["actual"],
            "delta_ha": resultados["delta_ha"],
            "delta_pct": resultados["delta_pct"],
            "png_comparativa_url": resultados.get("png_comparativa_url")
        }
    except Exception as e:
        print(f"\n--- ERROR AL PROCESAR {alcaldia} ---")
        traceback.print_exc() 
        print("-----------------------------------\n")
        raise HTTPException(status_code=500, detail=f"Error procesando la imagen: {str(e)}")


@router.get("/perdida")
def get_perdida(alcaldia: str):
    try:
        clasificador = ClasificadorDeforestacion(alcaldia=alcaldia, anio_base=2016, anio_actual=2024)
        
        # Extraemos las coordenadas matemáticas exactas
        puntos_reales = clasificador.obtener_puntos_perdida()
        
        return {
            "alcaldia": alcaldia, 
            "puntos": puntos_reales, 
            "total": len(puntos_reales)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculando puntos: {str(e)}")