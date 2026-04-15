from flask import Flask
from app.config import Config
from app.extensions import db, login_manager

def create_app():
    app = Flask(__name__,
                template_folder='../templates',
                static_folder='../static')
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)

    from routes.auth import auth_bp
    from routes.contacts import contacts_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(contacts_bp)

    with app.app_context():
        from models.user import User
        from models.contacts import Contact
        db.create_all()

    return app