from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, devis, admin

app = FastAPI(
    title="LP Nettoyage API",
    description="API full stack pour LP Services de Nettoyage",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://lpnettoyage.fr"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(auth.router, prefix="/api/auth", tags=["Authentification"])
app.include_router(devis.router, prefix="/api/devis", tags=["Devis Public"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])

@app.get("/")
def root():
    return {"message": "LP Nettoyage API - OK", "version": "1.0.0"}
