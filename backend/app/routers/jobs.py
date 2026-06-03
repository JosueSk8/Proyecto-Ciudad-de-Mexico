from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlmodel import Session, select
import uuid
import asyncio

# IMPORTACIONES RELATIVAS (usando un punto para la misma carpeta)
from app.database import get_session, engine 
from app.models import JobStatus

router = APIRouter()

async def procesar_knn_background(job_id: str, alcaldia: str):
    with Session(engine) as db:
        statement = select(JobStatus).where(JobStatus.job_id == job_id)
        job = db.exec(statement).first()
        if job:
            job.status = "running"
            job.message = f"Descargando imágenes Sentinel-2 para {alcaldia}..."
            db.add(job)
            db.commit()
    
    await asyncio.sleep(4)

    with Session(engine) as db:
        statement = select(JobStatus).where(JobStatus.job_id == job_id)
        job = db.exec(statement).first()
        if job:
            job.message = "Calculando NDVI y ejecutando algoritmo k-Vecinos Más Cercanos..."
            db.add(job)
            db.commit()

    await asyncio.sleep(5)

    with Session(engine) as db:
        statement = select(JobStatus).where(JobStatus.job_id == job_id)
        job = db.exec(statement).first()
        if job:
            job.status = "done"
            job.message = "Análisis completado exitosamente."
            job.result_url = f"/resultados/mapa_{alcaldia.lower()}.geojson"
            db.add(job)
            db.commit()

@router.post("/iniciar", response_model=JobStatus)
def iniciar_analisis(alcaldia: str, background_tasks: BackgroundTasks, db: Session = Depends(get_session)):
    nuevo_id = str(uuid.uuid4())
    
    nuevo_job = JobStatus(
        job_id=nuevo_id,
        alcaldia=alcaldia,
        status="pending",
        message=f"Encolando análisis kNN para {alcaldia}..."
    )
    
    db.add(nuevo_job)
    db.commit()
    db.refresh(nuevo_job)
    
    background_tasks.add_task(procesar_knn_background, nuevo_id, alcaldia)
    
    return nuevo_job

@router.get("/{job_id}/status", response_model=JobStatus)
def obtener_estado_job(job_id: str, db: Session = Depends(get_session)):
    statement = select(JobStatus).where(JobStatus.job_id == job_id)
    job = db.exec(statement).first()
    
    if not job:
        raise HTTPException(status_code=404, detail=f"El análisis {job_id} no existe")
    
    return job