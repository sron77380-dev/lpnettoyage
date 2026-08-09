from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Devis
from app.schemas import DevisCreate, DevisResponse
from typing import Optional

router = APIRouter()

TARIFS = {
    "general": 25,
    "bureau": 22,
    "airbnb": 30,
    "vitres": 35,
    "rangement": 28,
    "fin_chantier": 40,
    "autre": 30
}

@router.post("/", response_model=DevisResponse)
def create_devis(devis_data: DevisCreate, db: Session = Depends(get_db)):
    # Calcul automatique
    montant = None
    if devis_data.surface and devis_data.type_intervention in TARIFS:
        montant = devis_data.surface * TARIFS[devis_data.type_intervention]

    devis = Devis(
        nom_client=devis_data.nom,
        email_client=devis_data.email,
        telephone=devis_data.telephone,
        type_intervention=devis_data.type_intervention,
        surface_m2=devis_data.surface,
        nb_pieces=devis_data.nb_pieces,
        adresse=devis_data.adresse,
        date_souhaitee=devis_data.date_souhaitee,
        description=devis_data.description,
        montant_estime=montant,
        status="nouveau"
    )
    db.add(devis)
    db.commit()
    db.refresh(devis)
    return devis

@router.get("/")
def list_devis_public(db: Session = Depends(get_db)):
    # Endpoint public pour le simulateur
    return {"message": "Utilisez POST /api/devis/ pour créer un devis"}
