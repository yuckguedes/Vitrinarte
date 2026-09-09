import os
from flask import Blueprint, render_template, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from datetime import datetime
from werkzeug.utils import secure_filename
from app import db
from app.models.tables import Arte
from app.models.forms import ArteForm
from app.cloudinary_config import cloudinary, CLOUDINARY_ENABLED
from cloudinary.uploader import upload, destroy

artes_bp = Blueprint('artes', __name__)

# Função para gerar um nome para as imagens para mandar ao cloudinary, evitando também duplicação de imagem
def gerar_nome_seguro(original_filename, usuario_id):
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    nome_seguro = secure_filename(original_filename).replace(" ", "_")
    novo_nome = f"{usuario_id}_{timestamp}_{nome_seguro}"
    return novo_nome


def salvar_imagem_local(imagem, usuario_id):
    nome_arquivo = gerar_nome_seguro(imagem.filename, usuario_id)
    caminho = os.path.join(current_app.config['UPLOAD_FOLDER'], nome_arquivo)
    imagem.save(caminho)
    return url_for('static', filename=f'uploads/{nome_arquivo}'), nome_arquivo


def remover_imagem_local(caminho_arquivo):
    if not caminho_arquivo:
        return

    nome_arquivo = caminho_arquivo.split('/')[-1]
    caminho = os.path.join(current_app.config['UPLOAD_FOLDER'], nome_arquivo)
    if os.path.exists(caminho):
        os.remove(caminho)


# Rota para criar arte
@artes_bp.route('/criar', methods=['GET', 'POST'])
@login_required
def criar_arte():
    form = ArteForm()

    if form.validate_on_submit():
        nome = form.nome.data
        descricao = form.descricao.data
        imagem = form.imagem.data

        url_imagem = None
        public_id = None

        if imagem:
            if CLOUDINARY_ENABLED:
                try:
                    nome_imagem = gerar_nome_seguro(imagem.filename, current_user.id)
                    resultado = upload(imagem, public_id=nome_imagem, folder="artes_usuarios")
                    url_imagem = resultado.get("secure_url")
                    public_id = resultado.get("public_id")
                except Exception as exc:
                    flash(f"Não foi possível fazer o upload da imagem: {exc}", "danger")
                    return render_template('criar.html', form=form)
            else:
                try:
                    url_imagem, public_id = salvar_imagem_local(imagem, current_user.id)
                except Exception as exc:
                    flash(f"Não foi possível salvar a imagem localmente: {exc}", "danger")
                    return render_template('criar.html', form=form)

        nova_arte = Arte(
            nome=nome,
            descricao=descricao,
            usuario_id=current_user.id,
            imagem=url_imagem,
            imagem_public_id=public_id
        )

        db.session.add(nova_arte)
        db.session.commit()

        flash("Arte criada com sucesso!", "success")
        return redirect(url_for('routes.index'))

    return render_template('criar.html', form=form)


#Rota para editar a arte criada
@artes_bp.route('/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar_arte(id):
    arte = Arte.query.get_or_404(id)

    if arte.usuario_id != current_user.id:
        flash("Você não tem permissão para editar essa arte.", "danger")
        return redirect(url_for('routes.index'))

    form = ArteForm(obj=arte)

    if form.validate_on_submit():
        arte.nome = form.nome.data
        arte.descricao = form.descricao.data

        imagem_nova = form.imagem.data
        if imagem_nova:
            if CLOUDINARY_ENABLED:
                try:
                    if arte.imagem_public_id:
                        destroy(arte.imagem_public_id)

                    nome_imagem = gerar_nome_seguro(imagem_nova.filename, current_user.id)
                    resultado = upload(imagem_nova, public_id=nome_imagem, folder="artes_usuarios")
                    arte.imagem = resultado.get("secure_url")
                    arte.imagem_public_id = resultado.get("public_id")
                except Exception as exc:
                    flash(f"Não foi possível atualizar a imagem: {exc}", "danger")
                    return render_template('editar_arte.html', form=form, arte=arte)
            else:
                try:
                    if arte.imagem_public_id:
                        remover_imagem_local(arte.imagem)

                    arte.imagem, arte.imagem_public_id = salvar_imagem_local(imagem_nova, current_user.id)
                except Exception as exc:
                    flash(f"Não foi possível atualizar a imagem localmente: {exc}", "danger")
                    return render_template('editar_arte.html', form=form, arte=arte)

        db.session.commit()
        flash("Arte atualizada com sucesso!", "success")
        return redirect(url_for('routes.index'))

    return render_template('editar_arte.html', form=form, arte=arte)


#Rota para excluir a arte criada
@artes_bp.route('/excluir/<int:id>', methods=['POST'])
@login_required
def excluir_arte(id):
    arte = Arte.query.get_or_404(id)

    if arte.usuario_id != current_user.id:
        flash("Você não tem permissão para excluir essa arte.", "danger")
        return redirect(url_for('routes.index'))

    if CLOUDINARY_ENABLED and arte.imagem_public_id:
        try:
            destroy(arte.imagem_public_id)
        except Exception:
            pass
    elif arte.imagem and arte.imagem.startswith('/static/uploads/'):
        remover_imagem_local(arte.imagem)

    db.session.delete(arte)
    db.session.commit()

    flash("Arte excluída com sucesso!", "success")
    return redirect(url_for('routes.index'))


#Rota para detalhes da obra
@artes_bp.route('/arte/<int:id>')
def detalhar_obra(id):
    arte = Arte.query.get_or_404(id)

    mensagem = (
        f"Olá, me interessei pela sua obra '{arte.nome}'! "
        "Vi ela na plataforma Vitrinarte. Poderia me passar mais informações?\n\n"
        f"{arte.imagem}"
    )

    return render_template('detalhe_arte.html', arte=arte, mensagem_whatsapp=mensagem)