export function descargarCSV(alcaldia, comparativa) {
  if (!comparativa) return;
  
  const cabeceras = "Alcaldia,Ano_Base,Ano_Actual,Bosque_Base_ha,Bosque_Actual_ha,Perdida_ha,Perdida_pct\n";
  const fila = `${alcaldia},2016,2024,${comparativa.base.ha_bosque},${comparativa.actual.ha_bosque},${comparativa.delta_ha},${comparativa.delta_pct}\n`;
  
  const blob = new Blob([cabeceras + fila], { type: 'text/csv;charset=utf-8;' });
  const url = URL.createObjectURL(blob);
  
  const link = document.createElement("a");
  link.href = url;
  link.setAttribute("download", `Resumen_Deforestacion_${alcaldia}.csv`);
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
}

export function descargarGeoJSON(alcaldia, puntosPerdida) {
  if (!puntosPerdida || puntosPerdida.length === 0) {
    alert("No hay puntos de deforestación para exportar en esta alcaldía.");
    return;
  }

  const geojsonObject = {
    type: "FeatureCollection",
    name: `Puntos_Perdida_${alcaldia}`,
    features: puntosPerdida.map(p => ({
      type: "Feature",
      geometry: {
        type: "Point",
        coordinates: [p.lon, p.lat] 
      },
      properties: {
        clase_base: p.clase_base,
        clase_actual: p.clase_actual,
        ndvi_base: p.NDVI_base,
        ndvi_actual: p.NDVI_actual
      }
    }))
  };

  const blob = new Blob([JSON.stringify(geojsonObject, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  
  const link = document.createElement("a");
  link.href = url;
  link.setAttribute("download", `Puntos_Deforestacion_${alcaldia}.geojson`);
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
}