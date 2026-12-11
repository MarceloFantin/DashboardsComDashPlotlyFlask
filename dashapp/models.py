from dashapp import database, login_manager
from flask_login import UserMixin


# O Flask-Login chama esta função a cada requisição para recarregar o usuário logado
# a partir do id guardado na sessão (cookie).
@login_manager.user_loader
def load_user(id_usuario):
    # database.session.get() é a forma atual; Usuario.query.get() está obsoleto no SQLAlchemy 2.x
    return database.session.get(Usuario, int(id_usuario))


# Tabela de usuários. UserMixin adiciona os métodos exigidos pelo Flask-Login
# (is_authenticated, get_id etc.)
class Usuario(database.Model, UserMixin):
    id = database.Column(database.Integer, primary_key=True)
    # Aumentado de 20 para 100 caracteres: nomes completos podem passar de 20
    nome = database.Column(database.String(100), nullable=False)
    # unique=True impede dois cadastros com o mesmo e-mail
    email = database.Column(database.String(120), unique=True, nullable=False)
    # O hash do bcrypt tem 60 caracteres (a senha em texto puro nunca é guardada)
    senha = database.Column(database.String(60), nullable=False)

    # Representação legível do objeto (útil ao depurar no terminal)
    def __repr__(self):
        return f"Usuario('{self.nome}', '{self.email}')"
