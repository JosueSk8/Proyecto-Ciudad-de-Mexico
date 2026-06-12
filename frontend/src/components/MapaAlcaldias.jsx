import { useEffect, useState } from 'react'
import { MapContainer, TileLayer, GeoJSON, CircleMarker, Tooltip, useMap } from 'react-leaflet'
import 'leaflet/dist/leaflet.css'
import { fetchAlcaldias } from '../api.js'

function FlyTo({ geojson, seleccionada }) {
  const map = useMap()
  useEffect(() => {
    if (!geojson || !seleccionada) return
    const feature = geojson.features.find(f => f.properties.alcaldia === seleccionada)
    if (!feature) return
    import('leaflet').then(({ default: L }) => {
      map.flyToBounds(L.geoJSON(feature).getBounds(), { duration: 0.8, padding: [40, 40] })
    })
  }, [seleccionada])
  return null
}

// 1. Diccionario de colores exactos para cada tipo de cobertura
const colorClase = {
  'pastizal': '#a6dba0',
  'urbano': '#404040',
  'agua': '#2166ac',
  'suelo_desnudo': '#d8b365',
  'deforestado': '#c2002f' 
}

export default function MapaAlcaldias({ seleccionada, onSeleccionar, colores, comparativa, puntosPerdida = [] }) {
  const [geojson, setGeojson] = useState(null)
  
  // 2. Estado para controlar qué capas (filtros) están encendidas
  const [filtros, setFiltros] = useState({
    'pastizal': true,
    'urbano': true,
    'suelo_desnudo': true,
    'agua': true,
    'deforestado': true
  })

  useEffect(() => {
    fetchAlcaldias().then(setGeojson).catch(console.error)
  }, [])

  const estilo = (feature) => {
    const nombre = feature.properties.alcaldia
    const isSelected = nombre === seleccionada
    return {
      color: '#ffffff',
      weight: isSelected ? 3 : 1,
      fillColor: colores[nombre] || '#2d6a4f',
      fillOpacity: isSelected ? 0.6 : 0.3,
    }
  }

  const onCadaFeature = (feature, layer) => {
    const nombre = feature.properties.alcaldia
    const ha = feature.properties.area_ha?.toLocaleString('es-MX', { maximumFractionDigits: 0 })
    layer.bindTooltip(`<strong>${nombre}</strong><br/>${ha} ha`, { sticky: true })
    layer.on('click', () => onSeleccionar(nombre))
    layer.on('mouseover', () => { if (nombre !== seleccionada) layer.setStyle({ fillOpacity: 0.55 }) })
    layer.on('mouseout',  () => { if (nombre !== seleccionada) layer.setStyle({ fillOpacity: 0.30 }) })
  }

  // Función para encender o apagar un filtro específico
  const toggleFiltro = (clase) => {
    setFiltros(prev => ({ ...prev, [clase]: !prev[clase] }))
  }

  // 3. Filtramos matemáticamente la lista de puntos antes de mandarlos al mapa
  const puntosVisibles = puntosPerdida.filter(p => filtros[p.clase_actual])

  const leyendaClases = [
    { color: '#1b7837', label: 'Bosque' },
    { color: '#c2002f', label: 'Deforestado' },
    { color: '#a6dba0', label: 'Pastizal' },
    { color: '#404040', label: 'Urbano' },
    { color: '#2166ac', label: 'Agua' },
    { color: '#d8b365', label: 'Suelo desnudo' },
  ]

  return (
    <div style={{ width: '100%', height: '450px', position: 'relative' }}>
      <MapContainer
        center={[19.35, -99.13]}
        zoom={10}
        style={{ width: '100%', height: '100%' }}
        scrollWheelZoom={true}
      >
        <TileLayer
          attribution='© OpenStreetMap contributors'
          url='https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png'
        />

        {geojson && (
          <GeoJSON
            key={seleccionada}
            data={geojson}
            style={estilo}
            onEachFeature={onCadaFeature}
          />
        )}

        {/* 4. Dibujamos solo los puntos visibles con sus colores dinámicos */}
        {puntosVisibles.map((p, i) => (
          <CircleMarker
            key={i}
            center={[p.lat, p.lon]}
            radius={4}
            pathOptions={{
              color: '#ffffff',
              fillColor: colorClase[p.clase_actual] || '#ef4444',
              fillOpacity: 0.9,
              weight: 1,
            }}
          >
            <Tooltip>
              <div style={{ fontSize: 12, lineHeight: 1.6 }}>
                <strong>Pérdida de bosque</strong><br />
                Convertido a: <b style={{textTransform: 'uppercase'}}>{p.clase_actual}</b><br />
                NDVI 2016: {Number(p.NDVI_base).toFixed(2)}<br />
                NDVI 2024: {Number(p.NDVI_actual).toFixed(2)}
              </div>
            </Tooltip>
          </CircleMarker>
        ))}

        {geojson && seleccionada && (
          <FlyTo geojson={geojson} seleccionada={seleccionada} />
        )}
      </MapContainer>

      {/* 5. EL PANEL FLOTANTE DE FILTROS INTERACTIVOS */}
      {seleccionada && puntosPerdida.length > 0 && (
        <div style={{
          position: 'absolute', top: 80, left: 12, zIndex: 1000,
          background: 'rgba(255,255,255,0.95)', borderRadius: 8,
          padding: '12px', boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
          fontSize: 12, display: 'flex', flexDirection: 'column'
        }}>
          <div style={{ fontWeight: 600, fontSize: 11, color: '#444', marginBottom: 8, textTransform: 'uppercase' }}>
            Filtro de Puntos
          </div>
          {Object.keys(colorClase).map(clase => (
            <label key={clase} style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 5, cursor: 'pointer', textTransform: 'capitalize' }}>
              <input 
                type="checkbox" 
                checked={filtros[clase]} 
                onChange={() => toggleFiltro(clase)} 
                style={{ cursor: 'pointer' }}
              />
              <span style={{ width: 10, height: 10, background: colorClase[clase], borderRadius: 2 }} />
              {clase.replace('_', ' ')}
            </label>
          ))}
        </div>
      )}

      {/* Leyenda y tarjeta de resumen originales... */}
      {seleccionada && (
        <div style={{
          position: 'absolute', bottom: 24, left: 12, zIndex: 1000,
          background: 'rgba(255,255,255,0.95)', borderRadius: 10,
          padding: '10px 14px', boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
          fontSize: 12, display: 'flex', flexDirection: 'column', gap: 5
        }}>
          <div style={{ fontWeight: 600, fontSize: 11, color: '#555', marginBottom: 3 }}>
            COBERTURA — {seleccionada.toUpperCase()}
          </div>
          {leyendaClases.map(c => (
            <div key={c.label} style={{ display: 'flex', alignItems: 'center', gap: 7 }}>
              <span style={{ width: 10, height: 10, background: c.color, borderRadius: 2, flexShrink: 0 }} />
              <span>{c.label}</span>
            </div>
          ))}
        </div>
      )}

      {comparativa && seleccionada && (
        <div style={{
          position: 'absolute', top: 12, right: 12, zIndex: 1000,
          background: comparativa.delta_ha < 0 ? '#fef2f2' : '#f0fdf4',
          border: `1px solid ${comparativa.delta_ha < 0 ? '#fca5a5' : '#86efac'}`,
          borderRadius: 10, padding: '8px 14px',
          boxShadow: '0 2px 8px rgba(0,0,0,0.12)'
        }}>
          <div style={{ fontWeight: 700, color: comparativa.delta_ha < 0 ? '#991b1b' : '#166534', fontSize: 16 }}>
            {comparativa.delta_ha < 0 ? '▼' : '▲'} {Math.abs(comparativa.delta_pct).toFixed(1)}% bosque
          </div>
          <div style={{ color: '#666', fontSize: 11, marginTop: 2 }}>
            {comparativa.delta_ha < 0 ? 'perdida' : 'ganancia'} 2016-&gt;2024
          </div>
          <div style={{ color: '#888', fontSize: 11 }}>
            {Math.abs(comparativa.delta_ha).toFixed(1)} ha · {comparativa.puntos_perdida} puntos
          </div>
        </div>
      )}

      {!geojson && (
        <div style={{
          position: 'absolute', inset: 0, display: 'flex',
          alignItems: 'center', justifyContent: 'center',
          background: '#f5f5f0', fontSize: 14, color: '#666'
        }}>
          Cargando mapa...
        </div>
      )}
    </div>
  )
}