from flask import Flask, get_flashed_messages
from db_init import create_roles_and_permissions, add_trigger, create_views


def create_app(): 
    app = Flask(__name__)
    from config import Config
    app.config.from_object(Config)
    from routes.auth import auth_bp
    from routes.public import public_bp
    from routes.booking import booking_bp
    from routes.booked import booked_bp
    from routes.planes import planes_bp
    from routes.flights import flights_bp
    from routes.stats import stats_bp

# Registrazione delle blueprint 
    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(booking_bp)
    app.register_blueprint(booked_bp)
    app.register_blueprint(planes_bp)
    app.register_blueprint(flights_bp)
    app.register_blueprint(stats_bp)

    create_views()
    create_roles_and_permissions()
    add_trigger()
    
    return app
