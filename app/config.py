import os
from dotenv import load_dotenv

# Carrega variáveis do arquivo .env (útil para desenvolvimento local)
load_dotenv()

class Config:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')

    # -----------------------------------------------------------------
    # CONFIGURAÇÃO DE SEGURANÇA E BANCO DE DADOS
    # -----------------------------------------------------------------

    # 1. SECRET_KEY: Deve ser lida de uma variável de ambiente por segurança
    SECRET_KEY = os.environ.get('SECRET_KEY', 'FORM_SECURITY_KEY_PADRAO_NAO_SECRETA')
    
    DEBUG = os.environ.get('FLASK_DEBUG') == 'True' # Lê do ambiente, ou assume False

    # Define a URI do Banco de Dados:
    
    # Tenta ler a variável de ambiente (usada por Render, Heroku, etc.)
    DATABASE_URL = os.environ.get('DATABASE_URL')

    if DATABASE_URL:
        # Se DATABASE_URL existir, usa ela. 
        # O replace é para corrigir o prefixo 'postgres://' (antigo) para 'postgresql://' (novo)
        SQLALCHEMY_DATABASE_URI = DATABASE_URL.replace("postgres://", "postgresql://", 1)
        
    else:
        # Fallback LOCAL: Se não houver DATABASE_URL, usa as suas credenciais locais
        
        # Estas variáveis DEVEM ser definidas no seu arquivo .env local!
        LOCAL_PG_USER = os.environ.get('PG_USER', 'flask_user')
        LOCAL_PG_PASS = os.environ.get('PG_PASS', 'Vitrinarte_123')
        LOCAL_PG_DB = os.environ.get('PG_DB', 'artes_db')
        
        SQLALCHEMY_DATABASE_URI = f'postgresql://{LOCAL_PG_USER}:{LOCAL_PG_PASS}@localhost:5432/{LOCAL_PG_DB}'

    SQLALCHEMY_TRACK_MODIFICATIONS = False