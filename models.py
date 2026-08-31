from datetime import datetime, date, time
from sqlalchemy import (
    Boolean, BigInteger ,Column, Integer, String, Float, Date, Time, DateTime, ForeignKey, Text, Enum, VARCHAR
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum
from sqlalchemy.orm.base import _MappedAttribute
from db_connect import Base
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import UniqueConstraint, CheckConstraint

class Piani(enum.Enum):
    Economy = "Economy"
    Bussines = "Bussines"
    Firstclass = "Firstclass"


class Utente(Base):
    __tablename__ = "utenti"

    id_utente: Mapped[int] = mapped_column(primary_key=True)
    id_card: Mapped[str] = mapped_column(String(20), unique=True, nullable=True)
    email: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    # Salviamo la password hashata in _password (campo privato)
    _password: Mapped[str] = mapped_column("password", String(255), nullable=False)

    nome: Mapped[str] = mapped_column(String(50), nullable=False)
    cognome: Mapped[str] = mapped_column(String(50), nullable=False)
    cellulare: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    data_nascita: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)

    biglietti: Mapped[list["Biglietto"]] = relationship(
        back_populates="utente", cascade="all, delete-orphan"
    )

    # ===============================
    # Gestione sicura della password
    # ===============================
    @property
    def password(self):
        raise AttributeError("La password non puo' essere letta direttamente")

    @password.setter
    def password(self, password: str):
        """Quando assegniamo una password, la salviamo hashata"""
        self._password = generate_password_hash(password)

    def verifica_password(self, password: str) -> bool:
        """Verifica se la password fornita corrisponde all'hash salvato"""
        return check_password_hash(self._password, password)

    # ===============================
    # Conversione a dizionario (per API)
    # ===============================
    def to_dict(self) -> dict:
        return {
            "id": self.id_utente,
            "nome": self.nome,
            "cognome": self.cognome,
            "email": self.email,
            "cellulare": self.cellulare,
            "data_nascita": self.data_nascita.isoformat()
            if self.data_nascita
            else None,
            "is_admin": self.is_admin,
        }



class Compagnia(Base):
    __tablename__ = "compagnie"

    id_comp: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    _password: Mapped[str] = mapped_column("password", String(255), nullable=False)
    nome: Mapped[str] = mapped_column(String(20), nullable=False)
    p_iva: Mapped[str] = mapped_column(VARCHAR(11), unique=True, nullable=False)

    aerei: Mapped[list["Aereo"]] = relationship(
        back_populates="compagnia", cascade="all, delete-orphan"
    )

    @property
    def password(self):
        raise AttributeError("La password non puo' essere letta direttamente")

    @password.setter
    def password(self, password: str):
        """Quando assegniamo una password, la salviamo hashata"""
        self._password = generate_password_hash(password)

    def verifica_password(self, password: str) -> bool:
        """Verifica se la password fornita corrisponde all'hash salvato"""
        return check_password_hash(self._password, password)


class Aereo(Base):
    __tablename__ = "aerei"

    id_aereo: Mapped[int] = mapped_column(primary_key=True)
    modello: Mapped[str | None] = mapped_column(String(20))
    n_posti: Mapped[int] = mapped_column(nullable=False)
    id_comp: Mapped[int] = mapped_column(ForeignKey("compagnie.id_comp"), nullable=False)

    compagnia: Mapped["Compagnia"] = relationship(back_populates="aerei")

    voli: Mapped[list["Volo"]] = relationship(back_populates="aereo")


class Aeroporto(Base):
    __tablename__ = "aeroporti"

    id_aeroporto: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    sigla: Mapped[str] = mapped_column(VARCHAR(3), nullable=False)
    paese: Mapped[str] = mapped_column(String(50), nullable=False)
    citta: Mapped[str] = mapped_column(String(50), nullable=False)
    fuso_orario: Mapped[int] = mapped_column(nullable=False)

    tratte_partenza: Mapped[list["Tratta"]] = relationship(
        "Tratta", back_populates="partenza", foreign_keys="Tratta.id_partenza"
    )
    tratte_arrivo: Mapped[list["Tratta"]] = relationship(
        "Tratta", back_populates="arrivo", foreign_keys="Tratta.id_arrivo"
    )


class Tratta(Base):
    __tablename__ = "tratte"

    id_tratta: Mapped[int] = mapped_column(primary_key=True)
    id_partenza: Mapped[int] = mapped_column(
        ForeignKey("aeroporti.id_aeroporto"), nullable=False
    )
    id_arrivo: Mapped[int] = mapped_column(
        ForeignKey("aeroporti.id_aeroporto"), nullable=False
    )

    # Nuove colonne nel DB
    citta_partenza: Mapped[str] = mapped_column(String(50), nullable=False)
    citta_arrivo: Mapped[str] = mapped_column(String(50), nullable=False)

    partenza: Mapped["Aeroporto"] = relationship(
        "Aeroporto", back_populates="tratte_partenza", foreign_keys=[id_partenza]
    )
    arrivo: Mapped["Aeroporto"] = relationship(
        "Aeroporto", back_populates="tratte_arrivo", foreign_keys=[id_arrivo]
    )

    voli: Mapped[list["Volo"]] = relationship(back_populates="tratta")

    __table_args__ = (
        CheckConstraint("citta_partenza <> citta_arrivo", name="chk_citta_diverse"),
    )
    # ===============================
    # Aggiornamento automatico delle citta
    # ===============================
    def aggiorna_citta(self):
        """Sincronizza i nomi delle citta' con gli aeroporti collegati"""
        if self.partenza:
            self.citta_partenza = self.partenza.citta
        if self.arrivo:
            self.citta_arrivo = self.arrivo.citta


class Volo(Base):
    __tablename__ = "voli"
    _table_args__ = (
        UniqueConstraint("id_aereo", "data_ora_p", name="uq_volo_aereo_data"),
    )
    id_volo: Mapped[int] = mapped_column(primary_key=True)
    gate: Mapped[str] = mapped_column(VARCHAR(3), nullable=False)

    data_ora_p: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    durata: Mapped[time] = mapped_column(Time, nullable=False)
    data_ora_a: Mapped[datetime | None] = mapped_column(DateTime)

    economy_cost: Mapped[float] = mapped_column(Float, nullable=False)
    business_cost: Mapped[float] = mapped_column(Float, nullable=False)
    firstclass_cost: Mapped[float] = mapped_column(Float, nullable=False)

    id_aereo: Mapped[int] = mapped_column(ForeignKey("aerei.id_aereo"), nullable=False)
    id_tratta: Mapped[int] = mapped_column(ForeignKey("tratte.id_tratta"), nullable=False)
    
    posti_disponibili: Mapped[int] = mapped_column(Integer, nullable=False)  # NUOVO CAMPO


    biglietti: Mapped[list["Biglietto"]] = relationship(back_populates="volo")
    aereo: Mapped["Aereo"] = relationship(back_populates="voli")
    tratta: Mapped["Tratta"] = relationship(back_populates="voli")


#class Biglietto(Base):
#    __tablename__ = "biglietti"
#
#    id_biglietto: Mapped[int] = mapped_column(primary_key=True)
#    cod_cie: Mapped[str] = mapped_column(String(20), nullable=False)
#    nome: Mapped[str] = mapped_column(String(50), nullable=False)
#    cognome: Mapped[str] = mapped_column(String(50), nullable=False)
#    piano: Mapped[Piani] = mapped_column(Enum(Piani), nullable=False)
#    posto: Mapped[str] = mapped_column(VARCHAR(3), nullable=False)
#    costo: Mapped[float] = mapped_column(Float)

#    id_utente: Mapped[int] = mapped_column(
#        ForeignKey("utenti.id_utente"), nullable=False
#    )
#    id_itinerario: Mapped[int] = mapped_column(
#        ForeignKey("itinerari.id_itinerario"), nullable=False
#    )

#    utente: Mapped["Utente"] = relationship(back_populates="biglietti")
#    itinerario: Mapped["Itinerario"] = relationship(back_populates="biglietti")
#    extra: Mapped[list["ExtraBiglietto"]] = relationship(back_populates="biglietto")

class Biglietto(Base):
    __tablename__ = "biglietti"

    id_biglietto: Mapped[int] = mapped_column(primary_key=True)
    cod_cie: Mapped[str] = mapped_column(String(20), nullable=False)
    nome: Mapped[str] = mapped_column(String(50), nullable=False)
    cognome: Mapped[str] = mapped_column(String(50), nullable=False)
    piano: Mapped[Piani] = mapped_column(Enum(Piani), nullable=False)
    posto: Mapped[str] = mapped_column(VARCHAR(3), nullable=False)
    costo: Mapped[float] = mapped_column(Float)

    id_utente: Mapped[int] = mapped_column(ForeignKey("utenti.id_utente"), nullable=False)
    id_volo: Mapped[int] = mapped_column(ForeignKey("voli.id_volo", ondelete="CASCADE"), nullable=False)

    utente: Mapped["Utente"] = relationship(back_populates="biglietti")
    volo: Mapped["Volo"] = relationship(back_populates="biglietti")
    extra: Mapped[list["ExtraBiglietto"]] = relationship(back_populates="biglietto")
    __table_args__ = (
        UniqueConstraint('id_volo', 'posto', name='uq_volo_posto'),
    )

class Extra(Base):
    __tablename__ = "extra"

    id_extra: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(20), nullable=False)
    descr: Mapped[str | None] = mapped_column(Text)
    costo: Mapped[float] = mapped_column(Float, nullable=False)

    biglietti: Mapped[list["ExtraBiglietto"]] = relationship(back_populates="extra")


class ExtraBiglietto(Base):
    __tablename__ = "extra_biglietto"

    id_extra: Mapped[int] = mapped_column(
        ForeignKey("extra.id_extra"), primary_key=True
    )
    id_biglietto: Mapped[int] = mapped_column(
        ForeignKey("biglietti.id_biglietto"), primary_key=True
    )

    extra: Mapped["Extra"] = relationship(back_populates="biglietti")
    biglietto: Mapped["Biglietto"] = relationship(back_populates="extra")
