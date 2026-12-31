from flask import Flask
from config import Config
from app.extension import db, jwt
from flask_migrate import Migrate


def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)

    db.init_app(app)
    jwt.init_app(app)
    migrate = Migrate(app, db)

    from app.routes.auth import auth_bp
    from app.routes.movies import movie_bp
    from app.routes.theater import theater_bp
    from app.routes.movie_schedule import movie_schedule_bp
    from app.routes.reservation import reservation_bp

    app.register_blueprint(auth_bp, url_prefix='/api/v1/auth')
    app.register_blueprint(movie_bp, url_prefix="/api/v1/")
    app.register_blueprint(theater_bp, url_prefix='/api/v1')
    app.register_blueprint(movie_schedule_bp, url_prefix='/api/v1')
    app.register_blueprint(reservation_bp, url_prefix='/api/v1')

    return app