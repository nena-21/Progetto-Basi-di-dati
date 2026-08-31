#inseriamo query e trigger per il database
from sqlalchemy import create_engine, MetaData, text
from sqlalchemy.orm import sessionmaker
from werkzeug.security import generate_password_hash
from models import *
from db_connect import get_session, get_engine
import random


def create_views():
    session = get_session('admin')
    try:
        session.execute(text("""
            CREATE OR REPLACE VIEW utenti_pubblici AS
            SELECT nome, cognome
            FROM utenti;
        """))
        session.execute(text("""
            CREATE OR REPLACE VIEW utenti_compagnie AS
            SELECT id_utente, id_card, nome, cognome, email
            FROM utenti;
        """))
        session.commit()
    finally:
        session.close()

def create_roles_and_permissions():
    adminsession = get_session('admin')
    try:
        # =======================
        # Creazione ruoli
        # =======================
        adminsession.execute(text("""
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'ospite') THEN
                CREATE ROLE ospite WITH LOGIN PASSWORD 'ospite' NOINHERIT;
                GRANT CONNECT ON DATABASE ProgettoBasi TO ospite;
            END IF;
            IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'utente') THEN
                CREATE ROLE utente WITH LOGIN PASSWORD 'utente' NOINHERIT;
                GRANT CONNECT ON DATABASE ProgettoBasi TO utente;
            END IF;
            IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'compagnia') THEN
                CREATE ROLE compagnia WITH LOGIN PASSWORD 'compagnia' NOINHERIT;
                GRANT CONNECT ON DATABASE ProgettoBasi TO compagnia;
            END IF;
            IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'admin') THEN
                CREATE ROLE admin WITH LOGIN PASSWORD 'admin' NOINHERIT;
                GRANT CONNECT ON DATABASE ProgettoBasi TO admin;
            END IF;
        END
        $$;
        """))

        # =======================
        # Assegnazione permessi
        # =======================
        adminsession.execute(text("""
        -- Tabelle utenti
        GRANT SELECT ON TABLE utenti_pubblici TO ospite;
        GRANT SELECT, INSERT, UPDATE ON TABLE utenti TO utente;
        GRANT SELECT ON TABLE utenti_compagnie TO compagnia;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE utenti TO admin;
        GRANT USAGE, SELECT, UPDATE ON SEQUENCE utenti_id_utente_seq TO utente;


        -- Tabelle tratte
        GRANT SELECT ON TABLE tratte TO ospite;
        GRANT SELECT, INSERT, UPDATE ON TABLE tratte TO utente;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE tratte TO compagnia;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE tratte TO admin;
        GRANT USAGE, SELECT, UPDATE ON SEQUENCE tratte_id_tratta_seq TO compagnia;


        -- Tabelle aeroporti
        GRANT SELECT ON TABLE aeroporti TO ospite;
        GRANT SELECT ON TABLE aeroporti TO utente;
        GRANT SELECT, INSERT, UPDATE ON TABLE aeroporti TO compagnia;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE aeroporti TO admin;

        -- Tabelle compagnie
        GRANT SELECT ON TABLE compagnie TO ospite;
        GRANT SELECT ON TABLE compagnie TO utente;
        GRANT SELECT, INSERT, UPDATE ON TABLE compagnie TO compagnia;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE compagnie TO admin;
        GRANT USAGE, SELECT, UPDATE ON SEQUENCE compagnie_id_comp_seq TO compagnia;

        -- Tabelle aerei
        GRANT SELECT ON TABLE aerei TO ospite;
        GRANT SELECT, INSERT ON TABLE aerei TO utente;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE aerei TO compagnia;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE aerei TO admin;
        GRANT USAGE, SELECT, UPDATE ON SEQUENCE aerei_id_aereo_seq TO compagnia;

        -- Tabelle biglietti
        GRANT SELECT ON TABLE biglietti TO ospite;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE biglietti TO utente;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE biglietti TO compagnia;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE biglietti TO admin;

        GRANT USAGE, SELECT, UPDATE ON SEQUENCE biglietti_id_biglietto_seq TO utente;
        GRANT USAGE, SELECT ON SEQUENCE biglietti_id_biglietto_seq TO compagnia;

        -- Tabelle extra
        GRANT SELECT ON TABLE extra TO ospite;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE extra TO utente;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE extra TO compagnia;
        GRANT USAGE, SELECT, UPDATE ON SEQUENCE extra_id_extra_seq TO admin;


        -- Tabelle extra_biglietto
        REVOKE ALL ON TABLE extra_biglietto FROM ospite;
        GRANT SELECT, INSERT, DELETE ON TABLE extra_biglietto TO utente;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE extra_biglietto TO compagnia;
        GRANT ALL PRIVILEGES ON TABLE extra_biglietto TO admin;

        -- Tabelle voli
        GRANT SELECT ON TABLE voli TO ospite;
        GRANT SELECT ON TABLE voli TO utente;
        GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE voli TO compagnia;
        GRANT ALL PRIVILEGES ON TABLE voli TO admin;
        GRANT USAGE, SELECT, UPDATE ON SEQUENCE voli_id_volo_seq TO compagnia;

        """))

        adminsession.commit()
        print("Ruoli e permessi creati correttamente!")
    except Exception as e:
        adminsession.rollback()
        print("Errore nella creazione di ruoli e permessi:", e)
    finally:
        adminsession.close()



def add_trigger():
    adminsession = get_session('admin')
    try:
        # Funzione per check minimo layover
        adminsession.execute(text("""
        CREATE OR REPLACE FUNCTION check_min_layover()
        RETURNS TRIGGER AS $$
        DECLARE
            prev_arrival TIMESTAMP;
        BEGIN
            IF NEW.ordine > 1 THEN
                SELECT v.data_ora_a
                INTO prev_arrival
                FROM itinerario_voli iv
                JOIN voli v ON iv.id_volo = v.id_volo
                WHERE iv.id_itinerario = NEW.id_itinerario
                  AND iv.ordine = NEW.ordine - 1;

                IF prev_arrival IS NOT NULL AND NEW.data_ora_p < prev_arrival + INTERVAL '2 hours' THEN
                    RAISE EXCEPTION 'Scalo troppo breve! Devono esserci almeno 2 ore tra voli consecutivi';
                END IF;
            END IF;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
        """))

        # Funzione trigger per aggiornare posti disponibili
        adminsession.execute(text("""
        CREATE OR REPLACE FUNCTION aggiorna_posti_disponibili()
        RETURNS TRIGGER AS $$
        BEGIN
            UPDATE voli
            SET posti_disponibili = posti_disponibili - 1
            WHERE id_volo = NEW.id_volo;

            IF (SELECT posti_disponibili FROM voli WHERE id_volo = NEW.id_volo) < 0 THEN
                RAISE EXCEPTION 'Posti insufficienti per il volo %', NEW.id_volo;
            END IF;

            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql SECURITY DEFINER;
        """))

        # Trigger sulla tabella biglietti
        adminsession.execute(text("""
        DROP TRIGGER IF EXISTS trigger_aggiorna_posti ON biglietti;

        CREATE TRIGGER trigger_aggiorna_posti
        AFTER INSERT ON biglietti
        FOR EACH ROW
        EXECUTE FUNCTION aggiorna_posti_disponibili();
        """))

        adminsession.commit()
    finally:
        adminsession.close()


    