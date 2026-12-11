# Script para criar o banco de dados (rodar uma única vez: python criar_banco.py)
from dashapp import server, database
# O import dos models é obrigatório: é ele que "registra" a tabela Usuario no SQLAlchemy.
# Sem esse import, o create_all() não saberia quais tabelas criar.
from dashapp.models import Usuario  # noqa: F401

# O Flask-SQLAlchemy só funciona dentro de um "contexto da aplicação" (app_context)
with server.app_context():
    # Cria o arquivo instance/banco_de_dados.db e todas as tabelas dos models (se ainda não existirem)
    database.create_all()
