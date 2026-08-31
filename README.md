# progettobasi

🔹 1. Creazione del database fisico

Scegli il DBMS (Postgres è consigliato, ma puoi usare anche MySQL o SQLite per semplicità).

Scrivi gli script SQL (o usa SQLAlchemy) per:

creare le tabelle con i vincoli (PRIMARY KEY, FOREIGN KEY, NOT NULL, ecc.),

inserire un dataset di prova (anche inventato, ma realistico: compagnie, aerei, tratte, passeggeri, biglietti…).

🔹 2. Back-end con Flask + SQLAlchemy

Crea la struttura base del progetto Flask:

/project
 ├── app.py
 ├── models.py
 ├── routes/
 ├── templates/
 ├── static/


In models.py definisci le entità con SQLAlchemy.

Implementa le API principali:

- L’utente deve registrarsi/login → serve API per creare utente e autenticare.

- Deve cercare voli → serve API per elencare i voli con filtri.

- Deve prenotare un biglietto → serve API per creare biglietto e controllare disponibilità.

- Deve vedere i propri biglietti → serve API per recuperare biglietti di un utente.

- Admin/compagnia deve inserire nuovi voli → serve API per aggiungere/modificare voli.

🔹 3. Front-end minimale

HTML + CSS (puoi usare Bootstrap per fare più veloce).

Template Jinja2 per integrarsi con Flask.

Pagine base:

home con ricerca voli,

login/registrazione,

pagina compagnia per gestire tratte,

pagina passeggero con prenotazioni,

dettaglio volo + acquisto biglietto.

🔹 4. Funzionalità avanzate (opzionali ma consigliate per un voto alto)

Vincoli di integrità → trigger SQL o logica nel back-end.

Sicurezza → hashing password, gestione ruoli (compagnia vs passeggero).

Performance → indici su campi di ricerca frequenti (es. città partenza/arrivo).

Astrazione → sfruttare ORM SQLAlchemy invece di scrivere query raw.

🔹 5. Documentazione

Struttura consigliata dal docente:

Introduzione

Funzionalità principali

Progettazione concettuale + logica (già fatti)

Query principali

Scelte progettuali (vincoli, sicurezza, indici…)

Tecnologie usate

Contributo dei membri

Scrivi le query SQL più interessanti (es. ricerca voli con scali min. 2h).

Documenta anche eventuali scelte architetturali.

🔹 6. Consegna finale

File .zip con:

codice sorgente,

documentazione .pdf,

video demo (max 10 min) con screen capture.
