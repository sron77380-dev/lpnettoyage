"""
LP Nettoyage API - Fichier unique pour Railway
"""
import os
import uuid
from datetime import datetime, timedelta
from typing import Optional
from decimal import Decimal

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy import create_engine, Column, String, Integer, DateTime, Numeric, Text, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import sessionmaker, declarative_base, Session, relationship
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/lpnettoyage")
SECRET_KEY = os.getenv("JWT_SECRET", "change-moi-en-production-32-caracteres-min")

TARIFS = {
    "general": 25, "bureau": 22, "airbnb": 30,
    "vitres": 35, "rangement": 28, "fin_chantier": 40, "autre": 30
}

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class User(Base):
    __tablename__ = "users"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    nom = Column(String(100), nullable=False)
    telephone = Column(String(20))
    adresse = Column(Text)
    code_postal = Column(String(10))
    ville = Column(String(100))
    role = Column(String(20), default="client")
    created_at = Column(DateTime, default=datetime.utcnow)
    devis = relationship("Devis", back_populates="client")

class Devis(Base):
    __tablename__ = "devis"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    client_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    nom_client = Column(String(100), nullable=False)
    email_client = Column(String(255), nullable=False)
    telephone = Column(String(20))
    type_intervention = Column(String(50), nullable=False)
    surface_m2 = Column(Integer)
    nb_pieces = Column(Integer)
    adresse = Column(Text)
    date_souhaitee = Column(DateTime)
    description = Column(Text)
    montant_estime = Column(Numeric(10, 2))
    status = Column(String(50), default="nouveau")
    notes_internes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    client = relationship("User", back_populates="devis")
    interventions = relationship("Intervention", back_populates="devis")

class Intervention(Base):
    __tablename__ = "interventions"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    devis_id = Column(UUID(as_uuid=True), ForeignKey("devis.id"))
    date_intervention = Column(DateTime, nullable=False)
    heure_debut = Column(String(10))
    heure_fin = Column(String(10))
    equipe = Column(String(100))
    statut = Column(String(50), default="planifie")
    rapport = Column(Text)
    photos = Column(JSONB)
    created_at = Column(DateTime, default=datetime.utcnow)
    devis = relationship("Devis", back_populates="interventions")

Base.metadata.create_all(bind=engine)class UserCreate(BaseModel):
    email: EmailStr
    password: str
    nom: str
    telephone: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: uuid.UUID
    email: str
    nom: str
    role: str
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut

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

class DevisUpdate(BaseModel):
    status: Optional[str] = None
    notes_internes: Optional[str] = None
    montant_estime: Optional[Decimal] = None

class InterventionCreate(BaseModel):
    devis_id: uuid.UUID
    date_intervention: datetime
    heure_debut: Optional[str] = None
    equipe: Optional[str] = None

class StatsResponse(BaseModel):
    nouveaux: int
    contactes: int
    valides: int
    refuses: int
    termines: int
    total: int
    ca_mois: float
    ca_total: float

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict):
    expire = datetime.utcnow() + timedelta(days=7)
    to_encode = {**data, "exp": expire}
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=401, detail="Token invalide")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token invalide ou expiré")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="Utilisateur non trouvé")
    return user

def require_admin(current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Accès réservé aux administrateurs")
    return current_user

app = FastAPI(title="LP Nettoyage API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])@app.post("/api/auth/register", response_model=UserOut)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(status_code=400, detail="Email déjà utilisé")
    user = User(email=user_data.email, password_hash=get_password_hash(user_data.password), nom=user_data.nom, telephone=user_data.telephone, role="client")
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@app.post("/api/auth/login", response_model=Token)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == credentials.email).first()
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(status_code=400, detail="Email ou mot de passe incorrect")
    access_token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": access_token, "token_type": "bearer", "user": {"id": user.id, "email": user.email, "nom": user.nom, "role": user.role}}

@app.post("/api/devis/")
def create_devis(devis_data: DevisCreate, db: Session = Depends(get_db)):
    montant = None
    if devis_data.surface and devis_data.type_intervention in TARIFS:
        montant = devis_data.surface * TARIFS[devis_data.type_intervention]
    devis = Devis(nom_client=devis_data.nom, email_client=devis_data.email, telephone=devis_data.telephone, type_intervention=devis_data.type_intervention, surface_m2=devis_data.surface, nb_pieces=devis_data.nb_pieces, adresse=devis_data.adresse, date_souhaitee=devis_data.date_souhaitee, description=devis_data.description, montant_estime=montant, status="nouveau")
    db.add(devis)
    db.commit()
    db.refresh(devis)
    return devis

@app.get("/api/admin/stats", response_model=StatsResponse)
def get_stats(admin=Depends(require_admin), db: Session = Depends(get_db)):
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    nouveaux = db.query(Devis).filter(Devis.status == "nouveau").count()
    contactes = db.query(Devis).filter(Devis.status == "contacte").count()
    valides = db.query(Devis).filter(Devis.status == "valide").count()
    refuses = db.query(Devis).filter(Devis.status == "refuse").count()
    termines = db.query(Devis).filter(Devis.status == "termine").count()
    total = db.query(Devis).count()
    ca_mois = db.query(func.coalesce(func.sum(Devis.montant_estime), 0)).filter(Devis.created_at >= thirty_days_ago, Devis.status.in_(["valide", "termine"])).scalar()
    ca_total = db.query(func.coalesce(func.sum(Devis.montant_estime), 0)).filter(Devis.status.in_(["valide", "termine"])).scalar()
    return {"nouveaux": nouveaux, "contactes": contactes, "valides": valides, "refuses": refuses, "termines": termines, "total": total, "ca_mois": float(ca_mois), "ca_total": float(ca_total)}

@app.get("/api/admin/devis")
def list_devis(status: Optional[str] = Query(None), page: int = Query(1, ge=1), limit: int = Query(20, ge=1, le=100), admin=Depends(require_admin), db: Session = Depends(get_db)):
    query = db.query(Devis)
    if status:
        query = query.filter(Devis.status == status)
    total = query.count()
    items = query.order_by(Devis.created_at.desc()).offset((page-1)*limit).limit(limit).all()
    return {"items": items, "total": total, "page": page, "pages": (total + limit - 1) // limit}

@app.patch("/api/admin/devis/{devis_id}")
def update_devis(devis_id: uuid.UUID, update_data: DevisUpdate, admin=Depends(require_admin), db: Session = Depends(get_db)):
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

@app.post("/api/admin/interventions")
def create_intervention(data: InterventionCreate, admin=Depends(require_admin), db: Session = Depends(get_db)):
    intervention = Intervention(devis_id=data.devis_id, date_intervention=data.date_intervention, heure_debut=data.heure_debut, equipe=data.equipe)
    db.add(intervention)
    db.commit()
    db.refresh(intervention)
    return intervention

@app.get("/api/admin/interventions")
def list_interventions(date_from: Optional[datetime] = None, date_to: Optional[datetime] = None, admin=Depends(require_admin), db: Session = Depends(get_db)):
    query = db.query(Intervention)
    if date_from:
        query = query.filter(Intervention.date_intervention >= date_from)
    if date_to:
        query = query.filter(Intervention.date_intervention <= date_to)
    return query.order_by(Intervention.date_intervention).all()

@app.get("/api/admin/clients")
def list_clients(admin=Depends(require_admin), db: Session = Depends(get_db)):
    clients = db.query(User).filter(User.role == "client").all()
    result = []
    for c in clients:
        devis_count = db.query(Devis).filter(Devis.client_id == c.id).count()
        ca = db.query(func.coalesce(func.sum(Devis.montant_estime), 0)).filter(Devis.client_id == c.id, Devis.status.in_(["valide", "termine"])).scalar()
        result.append({"id": c.id, "nom": c.nom, "email": c.email, "telephone": c.telephone, "adresse": c.adresse, "devis_count": devis_count, "ca_total": float(ca)})
    return result

@app.get("/api/admin/tarifs")
def get_tarifs(admin=Depends(require_admin)):
    return TARIFS

@app.on_event("startup")
def seed_admin():
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.email == "admin@lpnettoyage.fr").first()
        if not admin:
            admin = User(email="admin@lpnettoyage.fr", password_hash=get_password_hash("admin123"), nom="Admin LP", role="admin", telephone="06 12 34 56 78")
            db.add(admin)
            db.commit()
            print("✅ Admin créé")
    finally:
        db.close()

@app.get("/")
def root():
    return {"message": "LP Nettoyage API - OK", "version": "1.0.0"}
