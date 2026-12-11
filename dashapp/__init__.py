import os

from dash import Dash
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from flask_sqlalchemy import SQLAlchemy


# Cria a aplicação Dash. O Dash roda "por cima" de um servidor Flask interno.
app = Dash(__name__)

# Como vamos usar o Flask para gerenciar o login e estamos usando o Dash,
# não podemos criar o app com o Flask, que seria assim:
#   from flask import Flask
#   app = Flask(__name__)
# Então, para usar as extensões do Flask, pegamos o servidor Flask que o Dash já criou
# (app.server) e configuramos o LoginManager, o Bcrypt e o SQLAlchemy nele.
server = app.server

# Evita erros do Dash para componentes de telas que ainda não foram carregadas.
# Necessário porque cada página (login, dashboard...) só existe no layout quando a URL a chama.
app.config.suppress_callback_exceptions = True

# Configuração do servidor Flask para o LoginManager, Bcrypt e banco de dados
server.config.update(
    # Banco SQLite; o arquivo é criado na pasta "instance/"
    SQLALCHEMY_DATABASE_URI='sqlite:///banco_de_dados.db',
    # SECRET_KEY é a chave que assina o cookie de sessão do usuário logado.
    # Quem tiver essa chave consegue forjar sessões, então ela NÃO deve ficar no código
    # de um repositório público. Defina a variável de ambiente SECRET_KEY em produção;
    # o valor abaixo é apenas um padrão para desenvolvimento local.
    SECRET_KEY=os.environ.get('SECRET_KEY', 'chave-apenas-para-desenvolvimento'),
    # Desliga um recurso do SQLAlchemy que consome memória e não usamos
    SQLALCHEMY_TRACK_MODIFICATIONS=False
)

database = SQLAlchemy(server)       # ORM: comunicação com o banco de dados
login_manager = LoginManager(server)  # controle de sessão/login dos usuários
bcrypt = Bcrypt(server)             # criptografia (hash) das senhas

# Tela para onde o usuário é redirecionado ao tentar acessar uma página
# que exige login sem estar logado
login_manager.login_view = '/login'

# Este import fica no final de propósito (evita import circular):
# o views.py precisa de app, server, database e bcrypt, que só existem depois das linhas acima.
from dashapp import views  # noqa: E402,F401
