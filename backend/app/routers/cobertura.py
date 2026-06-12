import ee
from fastapi import APIRouter, HTTPException
from app.knn import ClasificadorDeforestacion

router = APIRouter()

import ee
import traceback # 1. Agregamos esta librería nativa de Python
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
        # 2. Imprimimos el error completo con pelos y señales en la terminal
        print(f"\n--- ERROR AL PROCESAR {alcaldia} ---")
        traceback.print_exc() 
        print("-----------------------------------\n")
        raise HTTPException(status_code=500, detail=f"Error procesando la imagen: {str(e)}")

# ... (deja tu función get_perdida igual por ahora) ...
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