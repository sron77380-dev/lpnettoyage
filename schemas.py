from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from uuid import UUID

# ========== AUTH ==========
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    nom: str
    telephone: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: UUID
    email: str
    nom: str
    role: str

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut

# ========== DEVIS PUBLIC ==========
class DevisCreate(BaseModel):
    nom: str
    email: EmailStr
    telephone: Optional[str] = None
    type_intervention: str
    surface: Optional[int] = None
    nb_pieces: Optional[int] = None
    adresse: Optional[str] = None
    date_souhaitee: Optional[datetime] = None
    description: Optional[str] = None

class DevisResponse(BaseModel):
    id: UUID
    nom_client: str
    email_client: str
    type_intervention: str
    surface_m2: Optional[int]
    montant_estime: Optional[Decimal]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True

# ========== ADMIN ==========
class DevisUpdate(BaseModel):
    status: Optional[str] = None
    notes_internes: Optional[str] = None
    montant_estime: Optional[Decimal] = None

class InterventionCreate(BaseModel):
    devis_id: UUID
    date_intervention: datetime
    heure_debut: Optional[str] = None
    equipe: Optional[str] = None

class InterventionOut(BaseModel):
    id: UUID
    devis_id: UUID
    date_intervention: datetime
    heure_debut: Optional[str]
    equipe: Optional[str]
    statut: str

    class Config:
        from_attributes = True

class StatsResponse(BaseModel):
    nouveaux: int
    contactes: int
    valides: int
    refuses: int
    termines: int
    total: int
    ca_mois: float
    ca_total: float

class TarifUpdate(BaseModel):
    type_intervention: str
    prix_m2: Decimal
