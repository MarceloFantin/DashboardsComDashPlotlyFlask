from dash import dcc, html, Input, Output, State, no_update
from dashapp import app, server, database, bcrypt
import plotly.express as px
import pandas as pd
from dashapp.models import Usuario
from flask_login import login_user, logout_user, current_user

# Carrega a base de vendas uma única vez, quando a aplicação sobe
df = pd.read_excel('Vendas.xlsx')

# Opções dos filtros: valores únicos das colunas + a opção "Todas"/"Todos"
lista_marcas = list(df['Marca'].unique())
lista_marcas.append('Todas')
lista_paises = list(df['País'].unique())
lista_paises.append('Todos')


# ---------------------------------------------------------------------------
# LAYOUTS (as telas)
# ---------------------------------------------------------------------------

# Tela inicial: cadastro de novo usuário
layout_homepage = html.Div(children=[
    # dcc.Location com refresh=True: permite que o callback redirecione a página
    # alterando o "pathname" (usado em criar_conta)
    dcc.Location(id='homepage_url', refresh=True),
    html.H2(children='Criar Conta'),
    html.Div(children=[
        dcc.Input(id='nome', type='text', placeholder='Digite seu nome'),
        dcc.Input(id='email', type='email', placeholder='Digite seu email'),
        dcc.Input(id='senha', type='password', placeholder='Digite sua senha'),
        html.Button('Criar Conta', id='botao_criarconta'),
        dcc.Link('Já tem uma conta? Faça login aqui.', '/login')
        ], className='form-column')  # classe CSS definida na pasta assets/
])

# Tela de login
# Obs.: os ids 'email' e 'senha' também existem na homepage. Isso funciona porque
# só uma dessas telas fica no layout por vez, mas é um ponto de atenção ao evoluir o projeto.
layout_login = html.Div(children=[
    dcc.Location(id='login_url', refresh=True),
    html.H2(children='Faça seu login'),
    html.Div(children=[
        dcc.Input(id='email', type='email', placeholder='Digite seu email'),
        dcc.Input(id='senha', type='password', placeholder='Digite sua senha'),
        html.Button('Fazer Login', id='botao_login'),
        dcc.Link('Não tem uma conta? Crie uma aqui.', '/')
        ], className='form-column')
])

# Tela exibida quando há erro de acesso (ex.: senha incorreta)
layout_erro = html.Div(children=[
    dcc.Location(id='erro_url', refresh=True),
    html.H2(children='Erro de acesso'),
    html.Div(children=[
        dcc.Link('Clique para criar uma conta', '/'),

        dcc.Link('Clique para fazer login', '/login')
    ], className='form-column')
])

# Tela para URLs que não existem
layout_404 = html.Div(children=[
    html.H2(children='Página não encontrada'),
    dcc.Link('Voltar para o início', '/')
])

# Gráficos iniciais do dashboard (sem filtro).
# fig: quantidade vendida por produto, agrupada por loja
fig = px.bar(df, x="Produto", y="Quantidade", color="ID Loja", barmode="group")
# fig2: relação entre quantidade e valor final; o tamanho da bolha é o valor unitário
fig2 = px.scatter(df, x="Quantidade", y="Valor Final", color="Produto", size="Valor Unitário", size_max=60)

# Tela do dashboard (só acessível para usuário logado)
# Nome corrigido: layout_dashboar -> layout_dashboard
layout_dashboard = html.Div(children=[
    dcc.Location(id='dashboard_url', refresh=True),
    html.H2(children='Meu Dashboard'),

    html.Div(children='''
        Dashboard de vendas em Python
    '''),

    # O texto deste subtítulo é alterado pelo callback selecionar_marca
    html.H3(children="Vendas de cada produto por loja", id='subtitulo'),

    # Filtro de marca (botões de rádio)
    dcc.RadioItems(lista_marcas, 'Todas', id='selecao_marcas', style={'display': 'flex', 'justifyContent': 'center', 'gap': '20px', 'margin': '15px 0'}),
    # Filtro de país (lista suspensa); suas opções são atualizadas conforme a marca escolhida
    dcc.Dropdown(lista_paises, 'Todos', id='selecao_paises', style={'width': '50%', 'margin': '0 auto 15px auto'}),
    dcc.Graph(
        id='vendas_por_loja',
        figure=fig
        ),

    dcc.Graph(
            id='distribucao_vendas',
            figure=fig2
        )
], style={'text-align': 'center'})


# dcc.Location é um componente do Dash que permite pegar a URL do site e
# enviar para o callback que vai carregar a página correta de acordo com a URL.
# Este é o layout "casca" do site: cabeçalho fixo + navbar + área onde cada página é injetada.
app.layout = html.Div(children=[
    dcc.Location(id='url', refresh=False),
    html.Div([html.H1(children='DashApp'),
              html.Div(id='navbar')  # preenchido pelo callback exibir_navbar
    ], className='align-left-right'),
    html.Div(id='conteudo_pagina')   # preenchido pelo callback carregar_pagina
])


# ---------------------------------------------------------------------------
# CALLBACKS
# ---------------------------------------------------------------------------

# Carrega a página conforme a URL do site (roteamento)
@app.callback(Output('conteudo_pagina', 'children'),
              Input('url', 'pathname'))
def carregar_pagina(pathname):
    if pathname == '/':
        return layout_homepage
    elif pathname == '/dashboard':
        # Rota protegida: só mostra o dashboard se o usuário estiver autenticado
        if current_user.is_authenticated:
            return layout_dashboard
        else:
            return dcc.Link('Você precisa estar logado para acessar o dashboard. Clique aqui para fazer login.', '/login')
    elif pathname == '/login':
        return layout_login
    elif pathname == '/erro':
        return layout_erro
    elif pathname == '/logout':
        # Encerra a sessão (se houver) e mostra a tela de login
        if current_user.is_authenticated:
            logout_user()
        return layout_login
    else:
        # Antes, uma URL desconhecida retornava None e deixava a tela em branco
        return layout_404


# Monta a barra de navegação: os links mudam se o usuário está logado ou não
@app.callback(Output('navbar', 'children'),
              Input('url', 'pathname'))
def exibir_navbar(pathname):
    # Em /logout o usuário acabou de sair, então mostramos só o link de login.
    # (Antes, a navbar ficava vazia nessa rota.)
    if pathname == '/logout' or not current_user.is_authenticated:
        return html.Div([
            dcc.Link('Login', '/login', className='button-link')
        ])
    return html.Div([
        dcc.Link('Dashboard', '/dashboard', className='button-link'),
        dcc.Link('Logout', '/logout', className='button-link')  # corrigido: "Loagout"
    ])


# Nesta callback o Output é o "pathname" do dcc.Location da homepage porque,
# quando o usuário clicar no botão de criar conta, a URL do site muda para
# /dashboard (ou /login, /erro) e o pathname é atualizado, redirecionando a página.
# State é usado para ler o valor dos inputs (nome, email e senha) sem disparar
# o callback a cada letra digitada; só o clique no botão (Input) dispara.
@app.callback(
    Output('homepage_url', 'pathname'),
    Input('botao_criarconta', 'n_clicks'),
    [State('nome', 'value'),
     State('email', 'value'),
     State('senha', 'value')],
    prevent_initial_call=True  # não executa quando a tela carrega, só após o clique
)
def criar_conta(n_clicks, nome, email, senha):
    # 1. valida os campos antes de tocar no banco
    if not nome or not email or not senha:
        return no_update  # mantém a tela como está

    # Padroniza os dados: remove espaços e deixa o e-mail em minúsculas
    nome = nome.strip()
    email = email.strip().lower()

    # 2. e-mail já cadastrado: leva o usuário para o login
    if Usuario.query.filter_by(email=email).first():
        return '/login'

    # 3. cria o usuário, guardando apenas o hash da senha (nunca a senha pura)
    senha_criptografada = bcrypt.generate_password_hash(senha).decode('utf-8')
    novo_usuario = Usuario(nome=nome, email=email, senha=senha_criptografada)
    try:
        database.session.add(novo_usuario)
        database.session.commit()
    except Exception:
        # Se algo falhar ao gravar, desfaz a transação para não deixar a sessão quebrada
        database.session.rollback()
        return '/erro'

    # Já deixa o usuário logado após criar a conta
    login_user(novo_usuario)
    return '/dashboard'


# Callback do login: valida e-mail e senha e redireciona
@app.callback(
    Output('login_url', 'pathname'),
    Input('botao_login', 'n_clicks'),
    [State('email', 'value'),
     State('senha', 'value')],
    prevent_initial_call=True
)
def fazer_login(n_clicks, email, senha):
    # 1. valida os campos antes de tocar no banco
    if not email or not senha:
        return no_update

    email = email.strip().lower()

    # 2. verifica se o usuário existe; se não, leva para a tela de cadastro
    usuario = Usuario.query.filter_by(email=email).first()
    if not usuario:
        return '/'

    # 3. compara a senha digitada com o hash guardado no banco
    if not bcrypt.check_password_hash(usuario.senha.encode('utf-8'), senha):
        return '/erro'

    login_user(usuario)
    return '/dashboard'


# Quando o usuário filtra a marca, mostra no dropdown apenas os países que têm essa marca.
# Se o país que estava selecionado não existir na nova lista, volta para "Todos"
# (antes, ficava um país inválido selecionado e os gráficos apareciam vazios).
@app.callback(
    Output('selecao_paises', 'options'),
    Output('selecao_paises', 'value'),
    Input('selecao_marcas', 'value'),
    State('selecao_paises', 'value')  # State: lê o país atual sem disparar o callback
)
def opcoes_paises(marca, pais_atual):
    if marca == 'Todas':
        paises_filtrados = lista_paises.copy()
    else:
        paises_filtrados = list(df.loc[df['Marca'] == marca, 'País'].unique())
        paises_filtrados.append('Todos')

    pais = pais_atual if pais_atual in paises_filtrados else 'Todos'
    return paises_filtrados, pais


# Este callback filtra e atualiza os gráficos de acordo com a marca e o país selecionados
@app.callback(
    # OUTPUTS - quem eu quero modificar: passar o id do item e a propriedade que será alterada
    Output('subtitulo', 'children'),
    # segundo output: gráfico de vendas por loja
    Output('vendas_por_loja', 'figure'),
    # terceiro output: gráfico de distribuição de vendas
    Output('distribucao_vendas', 'figure'),

    # INPUTS - quem está disparando a alteração (de onde vem o filtro):
    # id='selecao_marcas' e 'value' (o valor escolhido)
    Input('selecao_marcas', 'value'),
    # segundo input: valor do dropdown de países
    Input('selecao_paises', 'value')
)
def selecionar_marca(marca, pais):
    if marca == 'Todas' and pais == 'Todos':
        # Sem filtro: usa a base completa
        texto = 'Vendas de cada produto por loja'
        fig = px.bar(df, x="Produto", y="Quantidade", color="ID Loja", barmode="group")
        fig2 = px.scatter(df, x="Quantidade", y="Valor Final", color="Produto", size="Valor Unitário", size_max=60)
    else:
        df_filtrado = df.copy()
        if marca != 'Todas':
            # filtra o dataframe para a marca selecionada
            df_filtrado = df_filtrado.loc[df_filtrado['Marca'] == marca, :]
        if pais != 'Todos':
            # filtra o dataframe para o país selecionado
            df_filtrado = df_filtrado.loc[df_filtrado['País'] == pais, :]

        # Texto corrigido: faltava a palavra "produto"
        texto = f'Vendas de cada produto por loja - Marca: {marca} | País: {pais}'

        # recria os gráficos com os dados já filtrados
        fig = px.bar(df_filtrado, x="Produto", y="Quantidade", color="ID Loja", barmode="group")
        fig2 = px.scatter(df_filtrado, x="Quantidade", y="Valor Final", color="Produto", size="Valor Unitário", size_max=60)

    return texto, fig, fig2


# Como estamos usando o Flask para criar rotas próprias, é preciso usar @server.route
# (e não @app.route), pois "app" é do Dash e "server" é do Flask.
# Rota de exemplo que mostra que o Flask puro convive com o Dash: http://localhost:8050/nova_tela
@server.route('/nova_tela')
def nova_tela():
    return 'vc esta na pagina criada pelo flask '
