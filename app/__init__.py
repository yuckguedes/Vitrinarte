import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager

# Inicializar extensões sem passar "app"
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object('app.config.Config')
    
    # Garante que a pasta de uploads exista
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Inicializar extensões com o app
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"  # Definindo a rota de login
    
    from app.models.tables import User  # Importação dentro da função para evitar ciclo

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Importação atrasada dos Blueprints
    with app.app_context():

        from app.routes.auth import auth_bp
        from app.routes.routes import routes_bp
        from app.routes.artes import artes_bp
        
        app.register_blueprint(auth_bp)
        app.register_blueprint(routes_bp)
        app.register_blueprint(artes_bp)
    
    return app
