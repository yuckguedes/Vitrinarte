from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, FileField, TextAreaField
from wtforms.validators import DataRequired, EqualTo, Regexp
from flask_wtf.file import FileAllowed



class LoginForm(FlaskForm):
    username = StringField('Nome', validators=[DataRequired()])
    password = PasswordField('Senha', validators=[DataRequired()])

class RegisterForm(FlaskForm):
    username = StringField('Nome', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired()])
    telefone = StringField(
        'Telefone',
        validators=[
            DataRequired(),
            Regexp(r'^\(?\d{2}\)?\s?\d{4,5}-?\d{4}$', message="Telefone inválido. Use formato (99) 99999-9999")
        ]
    )
    password = PasswordField('Senha', validators=[DataRequired()])
    confirm_password = PasswordField('Confirme a Senha', validators=[DataRequired(), EqualTo('password')])

class ArteForm(FlaskForm):
    nome = StringField('Nome da Arte', validators=[DataRequired()])
    descricao = TextAreaField('Descrição', validators=[DataRequired()])
    imagem = FileField('Imagem da arte', validators=[FileAllowed(['jpg', 'jpeg', 'png'], 'Apenas imagens são permitidas')])