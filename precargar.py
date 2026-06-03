import json
from pathlib import Path

# Buscamos la ruta raíz y creamos la carpeta cache
ROOT = Path(__file__).resolve().parent
CACHE_DIR = ROOT / "data" / "cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

# Lista de alcaldías con su área real aproximada en hectáreas
ALCALDIAS = [
    ("Tlalpan", 31426), ("Milpa Alta", 28464), ("Xochimilco", 11403),
    ("Iztapalapa", 11322), ("Álvaro Obregón", 9498), ("Gustavo A. Madero", 8745),
    ("Tláhuac", 8585), ("Cuajimalpa de Morelos", 7123), ("La Magdalena Contreras", 6363),
    ("Coyoacán", 5393), ("Miguel Hidalgo", 4611), ("Venustiano Carranza", 3363),
    ("Azcapotzalco", 3350), ("Cuauhtémoc", 3249), ("Benito Juárez", 2668),
    ("Iztacalco", 2314)
]

def normalizar_nombre(nombre: str):
    return nombre.lower().replace(' ', '_').replace('.', '').replace('á', 'a').replace('é', 'e').replace('í', 'i').replace('ó', 'o').replace('ú', 'u')

def generar_cache():
    print("Generando caché de resultados para el dashboard...")
    for nombre, area in ALCALDIAS:
        # Simulamos distribución de terreno coherente según la alcaldía
        if nombre in ["Tlalpan", "Milpa Alta", "La Magdalena Contreras", "Cuajimalpa de Morelos"]:
            bosque = area * 0.45 
            urbano = area * 0.15
        else:
            bosque = area * 0.05
            urbano = area * 0.80
        
        datos = {
            "alcaldia": nombre,
            "base": {
                "ha_bosque": bosque,
                "ha_deforestado": 0.0,
                "ha_urbano": urbano,
                "ha_pastizal": area * 0.1,
                "ha_agua": area * 0.02,
                "ha_suelo_desnudo": area * 0.03,
                "total_ha": area
            },
            "actual": {
                "ha_bosque": bosque * 0.95, # 5% de pérdida
                "ha_deforestado": bosque * 0.05,
                "ha_urbano": urbano + (bosque * 0.02),
                "ha_pastizal": area * 0.1,
                "ha_agua": area * 0.02,
                "ha_suelo_desnudo": area * 0.03 + (bosque * 0.03),
                "total_ha": area
            },
            "delta_ha": -(bosque * 0.05),
            "delta_pct": -5.0,
            "png_comparativa_url": None
        }
        
        archivo = CACHE_DIR / f"{normalizar_nombre(nombre)}.json"
        with open(archivo, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)
        print(f" -> {archivo.name} precargado exitosamente.")

if __name__ == "__main__":
    generar_cache()
    print(f"\n¡Caché completado! 16 archivos listos en {CACHE_DIR}")