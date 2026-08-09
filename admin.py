from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from app.database import get_db
from app.models import Devis, Intervention, User
from fastapi import HTTPException
from app.schemas import DevisUpdate, InterventionCreate, InterventionOut, StatsResponse
from app.auth import get_current_user, require_admin
from typing import Optional, List
from datetime import datetime, timedelta
from uuid import UUID

router = APIRouter()

TARIFS = {
    "general": 25, "bureau": 22, "airbnb": 30,
    "vitres": 35, "rangement": 28, "fin_chantier": 40, "autre": 30
}

@router.get("/stats", response_model=StatsResponse)
def get_stats(admin=Depends(require_admin), db: Session = Depends(get_db)):
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)

    nouveaux = db.query(Devis).filter(Devis.status == "nouveau").count()
    contactes = db.query(Devis).filter(Devis.status == "contacte").count()
    valides = db.query(Devis).filter(Devis.status == "valide").count()
    refuses = db.query(Devis).filter(Devis.status == "refuse").count()
    termines = db.query(Devis).filter(Devis.status == "termine").count()
    total = db.query(Devis).count()

    ca_mois = db.query(func.coalesce(func.sum(Devis.montant_estime), 0)).filter(
        Devis.created_at >= thirty_days_ago,
        Devis.status.in_(["valide", "termine"])
    ).scalar()

    ca_total = db.query(func.coalesce(func.sum(Devis.montant_estime), 0)).filter(
        Devis.status.in_(["valide", "termine"])
    ).scalar()

    return {
        "nouveaux": nouveaux,
        "contactes": contactes,
        "valides": valides,
        "refuses": refuses,
        "termines": termines,
        "total": total,
        "ca_mois": float(ca_mois),
        "ca_total": float(ca_total)
    }

@router.get("/devis")
def list_devis(
    status: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    admin=Depends(require_admin),
    db: Session = Depends(get_db)
):
    query = db.query(Devis)
    if status:
        query = query.filter(Devis.status == status)

    total = query.count()
    devis = query.order_by(Devis.created_at.desc()).offset((page-1)*limit).limit(limit).all()

    return {
        "items": devis,
        "total": total,
        "page": page,
        "pages": (total + limit - 1) // limit
    }

@router.get("/devis/{devis_id}")
def get_devis(devis_id: UUID, admin=Depends(require_admin), db: Session = Depends(get_db)):
    devis = db.query(Devis).filter(Devis.id == devis_id).first()
    if not devis:
        raise HTTPException(status_code=404, detail="Devis non trouvé")
    return devis

@router.patch("/devis/{devis_id}")
def update_devis(
    devis_id: UUID,
    update_data: DevisUpdate,
    admin=Depends(require_admin),
    db: Session = Depends(get_db)
):
    devis = db.query(Devis).filter(Devis.id == devis_id).first()
    if not devis:
        raise HTTPException(status_code=404, detail="Devis non trouvé")

    if update_data.status:
        devis.status = update_data.status
    if update_data.notes_internes is not None:
        devis.notes_internes = update_data.notes_internes
    if update_data.montant_estime is not None:
        devis.montant_estime = update_data.montant_estime

    db.commit()
    db.refresh(devis)
    return devis

@router.delete("/devis/{devis_id}")
def delete_devis(devis_id: UUID, admin=Depends(require_admin), db: Session = Depends(get_db)):
    devis = db.query(Devis).filter(Devis.id == devis_id).first()
    if not devis:
        raise HTTPException(status_code=404, detail="Devis non trouvé")
    db.delete(devis)
    db.commit()
    return {"message": "Devis supprimé"}

@router.post("/interventions", response_model=InterventionOut)
def create_intervention(
    data: InterventionCreate,
    admin=Depends(require_admin),
    db: Session = Depends(get_db)
):
    intervention = Intervention(
        devis_id=data.devis_id,
        date_intervention=data.date_intervention,
        heure_debut=data.heure_debut,
        equipe=data.equipe
    )
    db.add(intervention)
    db.commit()
    db.refresh(intervention)
    return intervention

@router.get("/interventions")
def list_interventions(
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    admin=Depends(require_admin),
    db: Session = Depends(get_db)
):
    query = db.query(Intervention)
    if date_from:
        query = query.filter(Intervention.date_intervention >= date_from)
    if date_to:
        query = query.filter(Intervention.date_intervention <= date_to)
    return query.order_by(Intervention.date_intervention).all()

@router.get("/clients")
def list_clients(
    admin=Depends(require_admin),
    db: Session = Depends(get_db)
):
    clients = db.query(User).filter(User.role == "client").all()
    result = []
    for c in clients:
        devis_count = db.query(Devis).filter(Devis.client_id == c.id).count()
        ca = db.query(func.coalesce(func.sum(Devis.montant_estime), 0)).filter(
            Devis.client_id == c.id,
            Devis.status.in_(["valide", "termine"])
        ).scalar()
        result.append({
            "id": c.id,
            "nom": c.nom,
            "email": c.email,
            "telephone": c.telephone,
            "adresse": c.adresse,
            "devis_count": devis_count,
            "ca_total": float(ca)
        })
    return result

@router.get("/tarifs")
def get_tarifs(admin=Depends(require_admin)):
    return TARIFS

@router.put("/tarifs")
def update_tarifs(tarifs: dict, admin=Depends(require_admin)):
    global TARIFS
    TARIFS.update(tarifs)
    return TARIFS
