from typing import Optional
from sqlmodel import Field, SQLModel
from datetime import datetime

# Al heredar de SQLModel y poner table=True, esto se vuelve una tabla real
class JobStatus(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    job_id: str = Field(index=True, unique=True) # ID único de la tarea
    alcaldia: str
    status: str = Field(default="pending") # pending, running, done, error
    message: str = Field(default="Iniciando procesamiento...")
    result_url: Optional[str] = None
    fecha_creacion: datetime = Field(default_factory=datetime.utcnow)