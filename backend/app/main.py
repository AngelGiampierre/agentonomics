"""
Entrypoint de la API.
Ejecutar con: uvicorn app.main:app --reload
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import simulation_router, websocket_router
from app.services import simulation


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Inicializa la simulación al arrancar el servidor."""
    simulation.initialize(num_agents=200)
    yield
    simulation.stop()


app = FastAPI(
    title="EconSim API",
    description="API para simulación económica multi-agente",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS para desarrollo
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(simulation_router)
app.include_router(websocket_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
