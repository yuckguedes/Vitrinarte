from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models.forms import LoginForm, RegisterForm
from app.models.tables import User


#Blueprint
auth_bp = Blueprint('auth', __name__)


#Rota de login
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():

    if current_user.is_authenticated:  # Se já estiver logado, redireciona
        return redirect(url_for('routes.dashboard')) 

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash('Login realizado com sucesso!', 'success')
            return redirect(url_for('routes.dashboard'))
        else:
            flash('Nome ou senha inválidos', 'danger')

    return render_template('login.html', form=form)

#Rota de registro de usuário
@auth_bp.route('/registrar', methods=['GET', 'POST'])
def registrar():
    form = RegisterForm()
    if form.validate_on_submit():
        usuario_existente = User.query.filter(
            (User.username == form.username.data) | (User.email == form.email.data)
        ).first()

        if usuario_existente:
            flash('Email ou nome de usuário já cadastrados', 'danger')
        else:
            novo_usuario = User(
                username=form.username.data,
                email=form.email.data,
                telefone=form.telefone.data,
                password=form.password.data
            )
            db.session.add(novo_usuario)
            db.session.commit()
            flash('Conta criada com sucesso!', 'success')
            return redirect(url_for('auth.login'))

    return render_template('register.html', form=form)

#Rota de Logout
@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Você saiu da conta.', 'info')
    return redirect(url_for('auth.login'))
