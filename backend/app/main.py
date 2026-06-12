from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.knn import ClasificadorDeforestacion
from app.database import create_db_and_tables
# IMPORTANTE: Asegúrate de tener los 3 routers aquí
from app.routers import jobs, alcaldias, cobertura 

#clasificador = ClasificadorDeforestacion(k_vecinos=5)

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Inicializando Base de Datos Local...")
    create_db_and_tables()
    yield

app = FastAPI(title="CDMX Verde - Sistema de Detección", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MONTAMOS LOS 3 ROUTERS EN /api
app.include_router(jobs.router, prefix="/api/jobs", tags=["Jobs"])
app.include_router(alcaldias.router, prefix="/api/alcaldias", tags=["Alcaldias"])
app.include_router(cobertura.router, prefix="/api/cobertura", tags=["Cobertura"])

@app.get("/")
def read_root():
    return {"status": "online", "mensaje": "Servidor de Procesamiento Satelital Activo"}