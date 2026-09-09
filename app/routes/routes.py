from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from app import db
from app.models.tables import Arte, User


#Blueprint
routes_bp = Blueprint('routes', __name__)

#Página inicial
@routes_bp.route('/')
def index():

    #parte relacionada à paginação
    page = request.args.get('page', 1, type=int)
    por_pagina = 4

    artes = Arte.query.order_by(Arte.id.desc()).paginate(page=page, per_page=por_pagina)
    return render_template('base.html', artes=artes)


@routes_bp.route('/artistas')
def artistas():
    artistas_cadastrados = User.query.order_by(User.username.asc()).all()
    return render_template('artistas.html', artistas=artistas_cadastrados)


@routes_bp.route('/artista/<int:id>')
def perfil_artista(id):
    artista = db.session.get(User, id)
    if artista is None:
        return render_template('artista_perfil.html', artista=None, artes=[])

    artes = Arte.query.filter_by(usuario_id=artista.id).order_by(Arte.id.desc()).all()
    return render_template('artista_perfil.html', artista=artista, artes=artes)

#Painel para administração
@routes_bp.route('/dashboard')
@login_required
def dashboard():

    #parte relacionada à paginação
    page = request.args.get('page', 1, type=int)
    por_pagina = 6

    artes = Arte.query.filter_by(usuario_id=current_user.id)\
                      .order_by(Arte.id.desc())\
                      .paginate(page=page, per_page=por_pagina)
    
    return render_template('dashboard.html', name=current_user.username, artes=artes)
