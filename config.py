class Config:
    SECRET_KEY = '123456'              # Per i cookie e sessioni
    STATIC_FOLDER = 'static'           # Cartella file statici / immagini
    SQLALCHEMY_TRACK_MODIFICATIONS = False  # Disabilita il tracking per performance

    # URI generico di default, ad esempio admin
    SQLALCHEMY_DATABASE_URI = "postgresql+psycopg2://postgres:postgres@localhost:5432/ProgettoBasi"
