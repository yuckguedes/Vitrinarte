from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime
from app import db
from app.models.tables import Arte
from app.models.forms import ArteForm
from app.cloudinary_config import cloudinary
from cloudinary.uploader import upload, destroy

artes_bp = Blueprint('artes', __name__)

# Função para gerar um nome para as imagens para mandar ao cloudinary, evitando também duplicação de imagem
def gerar_nome_seguro(original_filename, usuario_id):
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    nome_seguro = original_filename.replace(" ", "_")  # evita problemas no Cloudinary
    novo_nome = f"{usuario_id}_{timestamp}_{nome_seguro}"
    return novo_nome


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
        if imagem:
            nome_imagem = gerar_nome_seguro(imagem.filename, current_user.id)
            
            # Upload para Cloudinary
            resultado = upload(imagem, public_id=nome_imagem, folder="artes_usuarios")

            # Pegamos a URL da imagem salva no Cloudinary
            url_imagem = resultado.get("secure_url")
            public_id = resultado.get("public_id")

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

    return render_template('/criar.html', form=form)


#Rota para editar a arte criada
@artes_bp.route('/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar_arte(id):
    arte = Arte.query.get_or_404(id)

    # Garante que o usuário só edite suas próprias artes
    if arte.usuario_id != current_user.id:
        flash("Você não tem permissão para editar essa arte.", "danger")
        return redirect(url_for('routes.index'))

    form = ArteForm(obj=arte)  # Pré-preenche com dados atuais

    if form.validate_on_submit():
        arte.nome = form.nome.data
        arte.descricao = form.descricao.data

        imagem_nova = form.imagem.data
        if imagem_nova:

            # Deleta a imagem antiga no Cloudinary, se houver
            if arte.imagem_public_id:
                destroy(arte.imagem_public_id)

            nome_imagem = gerar_nome_seguro(imagem_nova.filename, current_user.id)

            # Envia nova imagem pro Cloudinary
            resultado = upload(imagem_nova, public_id=nome_imagem, folder="artes_usuarios")

            # Atualiza a URL e public_id da imagem
            arte.imagem = resultado.get("secure_url")
            arte.imagem_public_id = resultado.get("public_id")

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

    # Exclui imagem do Cloudinary
    if (arte.imagem_public_id):
        destroy(arte.imagem_public_id)

    # Remove arte do banco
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