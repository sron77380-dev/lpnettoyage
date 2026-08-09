from sqlalchemy import Column, String, Integer, DateTime, Numeric, Enum, Text, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base
import uuid
from datetime import datetime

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
    role = Column(String(20), default="client")  # admin, operateur, client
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
    photos = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

    devis = relationship("Devis", back_populates="interventions")
