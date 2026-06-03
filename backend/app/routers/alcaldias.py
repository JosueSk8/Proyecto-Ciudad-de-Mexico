from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pathlib import Path
import json

router = APIRouter()

# Esto busca la carpeta 'data' subiendo 3 niveles desde este archivo
BASE_DIR = Path(__file__).resolve().parents[3] 
GEOJSON_PATH = BASE_DIR / "data" / "alcaldias" / "alcaldias_cdmx.geojson"

@router.get("/")
def get_alcaldias():
    """Devuelve el GeoJSON completo para dibujar el mapa en React"""
    if not GEOJSON_PATH.exists():
        # Si no has copiado el archivo, devolvemos un mapa vacío para que React no falle
        return {"type": "FeatureCollection", "features": []}
    
    data = json.loads(GEOJSON_PATH.read_text(encoding="utf-8"))
    return JSONResponse(content=data)

@router.get("/lista")
def lista_alcaldias():
    """Devuelve solo los nombres para llenar el menú desplegable"""
    if not GEOJSON_PATH.exists():
        return []
    
    gj = json.loads(GEOJSON_PATH.read_text(encoding="utf-8"))
    return [
        {
            "alcaldia": f["properties"]["alcaldia"],
            "area_ha": round(f["properties"].get("area_ha", 0), 1),
            "cve_mun": f["properties"].get("CVE_MUN", "")
        }
        for f in gj["features"]
    ]