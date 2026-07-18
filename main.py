from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.router import router as psc_router

app = FastAPI(
    title="Pequeño Sistema Cognitivo (PSC) - MVCS",
    description="Backend modular con soporte de inferencia deductiva e histórica basado en ACT-R",
    version="2.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Acoplar las rutas modularizadas
app.include_router(psc_router)