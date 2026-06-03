from fastapi import APIRouter

router = APIRouter()

@router.get("/comparativa")
def get_comparativa(alcaldia: str):
    # Simulamos datos matemáticos para probar la interfaz
    base_bosque = 5000.0 if alcaldia != "Milpa Alta" else 15000.0
    return {
        "alcaldia": alcaldia,
        "base": {
            "ha_bosque": base_bosque,
            "ha_deforestado": 0.0,
            "ha_urbano": 2000.0,
            "ha_pastizal": 1000.0,
            "ha_agua": 50.0,
            "ha_suelo_desnudo": 300.0,
            "total_ha": base_bosque + 3350.0
        },
        "actual": {
            "ha_bosque": base_bosque * 0.95, # Simulamos pérdida de bosque
            "ha_deforestado": base_bosque * 0.05,
            "ha_urbano": 2100.0,
            "ha_pastizal": 950.0,
            "ha_agua": 48.0,
            "ha_suelo_desnudo": 302.0,
            "total_ha": base_bosque + 3350.0
        },
        "delta_ha": -(base_bosque * 0.05),
        "delta_pct": -5.0,
        "png_comparativa_url": None
    }

@router.get("/perdida")
def get_perdida(alcaldia: str):
    return {"alcaldia": alcaldia, "puntos": [], "total": 0}