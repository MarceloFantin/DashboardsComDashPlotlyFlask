# DashApp – Dashboard de Vendas com Dash, Plotly e Flask

Aplicação web em Python que exibe um **dashboard interativo de vendas** (gráficos Plotly) protegido por **cadastro e login de usuários**.

O projeto nasceu de uma mentoria de Dashboards com Dash e Plotly e foi estendido com autenticação usando extensões do Flask.

## O que o projeto faz

- **Cadastro de usuários** (nome, e-mail e senha) com senha criptografada (bcrypt).
- **Login / logout** com controle de sessão (Flask-Login).
- **Dashboard protegido**: só é acessível para usuários logados.
- **Gráficos interativos** a partir da planilha `Vendas.xlsx`:
  - Barras: quantidade vendida por produto, agrupada por loja.
  - Dispersão: quantidade × valor final, com tamanho da bolha pelo valor unitário.
- **Filtros dinâmicos** por marca e país. Ao escolher uma marca, a lista de países mostra só os países que vendem essa marca.
- **Rota Flask pura** de exemplo (`/nova_tela`), mostrando que Dash e Flask convivem na mesma aplicação.

## Tecnologias

| Tecnologia | Uso |
|---|---|
| [Dash](https://dash.plotly.com/) | Interface web e callbacks |
| [Plotly Express](https://plotly.com/python/plotly-express/) | Gráficos |
| [Pandas](https://pandas.pydata.org/) + openpyxl | Leitura e filtro da planilha Excel |
| [Flask-SQLAlchemy](https://flask-sqlalchemy.palletsprojects.com/) | ORM / banco SQLite |
| [Flask-Login](https://flask-login.readthedocs.io/) | Sessão e autenticação |
| [Flask-Bcrypt](https://flask-bcrypt.readthedocs.io/) | Hash de senhas |

## Arquitetura (e por que o Flask aparece no projeto)

O **Dash é construído sobre o Flask**: todo `Dash(...)` cria internamente um servidor Flask, acessível em `app.server`.

O Dash não tem login nem banco de dados próprios. Por isso, em vez de criar o app com `Flask(__name__)`, criamos o app **Dash** e **configuramos as extensões do Flask no servidor que ele já fornece**:

```python
app = Dash(__name__)     # aplicação Dash (interface e callbacks)
server = app.server      # servidor Flask que roda por baixo do Dash

database = SQLAlchemy(server)       # banco de dados
login_manager = LoginManager(server)  # login
bcrypt = Bcrypt(server)             # criptografia de senha
```

Consequência prática: existem **dois "apps"** e cada um tem seu papel.

| Objeto | Tipo | Usar para |
|---|---|---|
| `app` | Dash | Layout, componentes, `@app.callback` |
| `server` | Flask | Configuração (`server.config`), `@server.route`, extensões Flask |

### Fluxo da aplicação

```mermaid
flowchart LR
    A[Navegador] -->|URL| B[dcc.Location]
    B --> C{carregar_pagina}
    C -->|/| D[Criar conta]
    C -->|/login| E[Login]
    C -->|/dashboard| F{Logado?}
    F -->|sim| G[Dashboard + filtros]
    F -->|não| E
    D & E --> H[(SQLite<br/>Usuario)]
    G --> I[(Vendas.xlsx<br/>via Pandas)]
```

O site é uma *single page app*: um único `dcc.Location` lê a URL e o callback `carregar_pagina` injeta o layout da tela correspondente.

### Estrutura de pastas

```
.
├── main.py              # ponto de entrada: sobe o servidor (porta 8050)
├── criar_banco.py       # cria as tabelas do banco (rodar uma vez)
├── Vendas.xlsx          # base de dados de vendas
├── Dashboard.ipynb      # notebook de exploração dos dados
├── requirements.txt     # dependências
├── instance/
│   └── banco_de_dados.db  # banco SQLite (usuários)
└── dashapp/
    ├── __init__.py      # cria app Dash, servidor Flask e configura extensões
    ├── models.py        # modelo Usuario (tabela do banco)
    ├── views.py         # layouts (telas) e callbacks
    └── assets/          # CSS carregado automaticamente pelo Dash
```

### Papel de cada arquivo

- **`dashapp/__init__.py`**: cria `app`, `server`, `database`, `login_manager` e `bcrypt`. Importa `views` por último para evitar import circular.
- **`dashapp/models.py`**: define a tabela `Usuario` e a função `load_user`, que o Flask-Login usa para recuperar o usuário logado.
- **`dashapp/views.py`**: contém as telas (layouts), o roteamento por URL, o cadastro, o login/logout e os callbacks dos filtros e gráficos.
- **`criar_banco.py`**: executa `database.create_all()` dentro do contexto do Flask.
- **`main.py`**: executa `app.run()`.

## Como executar

```bash
# 1. Clonar o repositório
git clone https://github.com/MarceloFantin/<nome-do-repositorio>.git
cd <nome-do-repositorio>

# 2. Criar e ativar o ambiente virtual
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/macOS

# 3. Instalar as dependências
pip install -r requirements.txt

# 4. (Opcional) Recriar o banco, caso a pasta instance/ não exista
python criar_banco.py

# 5. Iniciar a aplicação
python main.py
```

Acesse **http://localhost:8050**.

### Variáveis de ambiente (opcionais)

| Variável | Descrição |
|---|---|
| `SECRET_KEY` | Chave que assina a sessão do usuário. **Defina uma chave própria em produção.** |
| `DASH_DEBUG` | `1` (padrão) liga o modo debug; use `0` em produção. |

## Observações de segurança

- O repositório inclui o `instance/banco_de_dados.db` apenas para fins didáticos. As senhas ali são hashes bcrypt, mas **não suba um banco com usuários reais**.
- Nunca publique uma `SECRET_KEY` de produção no código.

## Autor

**Marcelo Fantin** – [GitHub](https://github.com/MarceloFantin)
