from _init_ import create_app
from sqlalchemy.orm import Session
from db_connect import Base, engine
from models import Utente, Aeroporto, Compagnia, Aereo, Tratta
from populate_db import popola_db
from sqlalchemy import text
from sqlalchemy import inspect


# def setup_database():
#     with engine.connect() as conn:
#         # Drop delle viste che dipendono da utenti
#         conn.execute(text("DROP VIEW IF EXISTS utenti_pubblici"))
#         conn.execute(text("DROP VIEW IF EXISTS utenti_compagnie"))
#         # Se vuoi eliminare tutte le tabelle con cascade:
#         conn.execute(text("DROP TABLE IF EXISTS utenti CASCADE"))
#         conn.execute(text("DROP TABLE IF EXISTS aeroporti CASCADE"))
#         conn.execute(text("DROP TABLE IF EXISTS compagnie CASCADE"))
#         conn.execute(text("DROP TABLE IF EXISTS aerei CASCADE"))
#         conn.execute(text("DROP TABLE IF EXISTS tratte CASCADE"))

#         conn.commit()
#     # 1. Crea tutte le tabelle se non esistono
#     Base.metadata.create_all(engine)
#     print("Tabelline create con successo!")

#     # 2. Popola il DB solo se non ci sono utenti
#     with Session(engine) as session:
#         if session.query(Utente).count() == 0:
#             print("Popolamento del database in corso...")
#             popola_db()
#             print("Database popolato con dati fittizi!")
#         else:
#             print("Database gia' popolato, niente da fare.")
def setup_database():
    # Crea le tabelle se non esistono
    # Base.metadata.create_all(engine)
    # print("Tabelle create con successo!")

    # inspector = inspect(engine)
    # existing_tables = inspector.get_table_names()

    # # Se NON ci sono tabelle, popola il DB
    # if not existing_tables:
    #     print("Nessuna tabella trovata, popolamento in corso...")
    #     popola_db()
    #     print("Database popolato con dati fittizi!")
    # else:
    #     print("Il database ha gia' delle tabelle, nessun popolamento necessario.")
    # Crea le tabelle se non esistono
    Base.metadata.create_all(engine)
    print("Tabelle create con successo!")

    # Popola sempre, ma popola solo le tabelle mancanti
    popola_db()
    print("Popolamento completato!")

if __name__ == "__main__":
    # Setup DB
    setup_database()

    # 3. Avvia l'app Flask
    app = create_app()
    app.run(debug=True, use_reloader=False)