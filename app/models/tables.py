from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model, UserMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    telefone = db.Column(db.String(20), nullable=False)
    password = db.Column(db.String(200), nullable=False)
    artes = db.relationship('Arte', backref='usuario', lazy=True, cascade='all, delete-orphan')
    artes = db.relationship('Arte', backref='usuario', lazy=True, cascade='all, delete-orphan')

    def __init__(self, username, email, telefone, password):
        self.username = username
        self.email = email
        self.telefone = telefone
        self.password = generate_password_hash(password)  # Hash da senha

    def check_password(self, password):
        return check_password_hash(self.password, password)

    def __repr__(self):
        return f"<User {self.username}>"

class Arte(db.Model):
    __tablename__ = "artes"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), nullable=False)
    descricao = db.Column(db.Text, nullable=True)
    imagem = db.Column(db.String(255))  # Caminho da imagem
    imagem_public_id = db.Column(db.String(255)) # public_id para o cloudinary
    usuario_id = db.Column(db.Integer, db.ForeignKey('users.id', name="fk_arte_usuario"), nullable=False)
    

    def __init__(self, nome, descricao, usuario_id, imagem, imagem_public_id):
        self.nome = nome
        self.descricao = descricao
        self.usuario_id = usuario_id
        self.imagem = imagem
        self.imagem_public_id = imagem_public_id

    def __repr__(self):
        return f"<Arte {self.nome}>"
