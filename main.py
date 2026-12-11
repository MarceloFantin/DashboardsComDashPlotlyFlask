# Ponto de entrada da aplicação: é este arquivo que deve ser executado (python main.py)
import os

# Importa o objeto "app" (Dash) criado em dashapp/__init__.py
from dashapp import app

if __name__ == '__main__':
    # O modo debug recarrega o servidor a cada alteração e mostra erros detalhados no navegador.
    # Em produção NÃO deve ficar ligado; por isso é controlado pela variável de ambiente DASH_DEBUG.
    # Padrão = ligado, para facilitar o desenvolvimento local.
    debug = os.environ.get('DASH_DEBUG', '1') == '1'
    app.run(debug=debug, port=8050)
