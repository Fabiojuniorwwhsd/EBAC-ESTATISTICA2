import pandas as pd
import numpy as np
from dash import Dash, dcc, html, Input, Output
import plotly.express as px
import plotly.graph_objects as go

# -------------------------
# 1) Leitura do dataset
# -------------------------
# Dica do professor: usar escapechar='\\' evita precisar renomear colunas manualmente.
# Se o seu CSV não tiver escapes, isso não atrapalha.
df = pd.read_csv('ecommerce_estatistica.csv', escapechar='\\')

# Caso existam colunas com '\\_' no nome, normaliza para '_'
df = df.rename(columns=lambda c: c.replace('\\_', '_'))

# -------------------------
# 2) Colunas usadas (ajuste aqui se necessário)
# -------------------------
COL_PRECO = 'Preço' if 'Preço' in df.columns else 'Preco'
COL_NOTA = 'Nota'
COL_AVALIACOES = 'N_Avaliações' if 'N_Avaliações' in df.columns else 'N_Avaliacoes'
COL_DESCONTO = 'Desconto'
COL_MARCA = 'Marca'
COL_MATERIAL = 'Material'
COL_GENERO = 'Gênero' if 'Gênero' in df.columns else 'Genero'
COL_TEMPORADA = 'Temporada'
COL_VENDIDOS = 'Qtd_Vendidos_Cod' if 'Qtd_Vendidos_Cod' in df.columns else None
COL_AVALIACOES_MM = 'N_Avaliações_MinMax' if 'N_Avaliações_MinMax' in df.columns else None

# -------------------------
# 3) App e Layout
# -------------------------
app = Dash(__name__)
server = app.server  # para deploy (gunicorn)
app.title = 'Dashboard E-commerce (EDA)'

# Opções dos filtros
marcas = sorted(df[COL_MARCA].dropna().unique().tolist()) if COL_MARCA in df.columns else []
materiais = sorted(df[COL_MATERIAL].dropna().unique().tolist()) if COL_MATERIAL in df.columns else []
generos = sorted(df[COL_GENERO].dropna().unique().tolist()) if COL_GENERO in df.columns else []
temporadas = sorted(df[COL_TEMPORADA].dropna().unique().tolist()) if COL_TEMPORADA in df.columns else []

app.layout = html.Div([
    html.H1('Dashboard Interativo (Dash + Plotly) — E-commerce', style={'marginBottom': '6px'}),
    html.P('Filtros atualizam os gráficos em tempo real (Marca, Material, Gênero e Temporada).', style={'marginTop': '0px'}),

    html.Div([
        html.Div([
            html.Label('Marca'),
            dcc.Dropdown(
                id='filtro-marca',
                options=[{'label': m, 'value': m} for m in marcas],
                multi=True,
                placeholder='Selecione uma ou mais marcas'
            ),
        ], style={'flex': '1', 'minWidth': '220px'}),

        html.Div([
            html.Label('Material'),
            dcc.Dropdown(
                id='filtro-material',
                options=[{'label': m, 'value': m} for m in materiais],
                multi=True,
                placeholder='Selecione um ou mais materiais'
            ),
        ], style={'flex': '1', 'minWidth': '220px'}),

        html.Div([
            html.Label('Gênero'),
            dcc.Dropdown(
                id='filtro-genero',
                options=[{'label': g, 'value': g} for g in generos],
                multi=True,
                placeholder='Selecione um ou mais gêneros'
            ),
        ], style={'flex': '1', 'minWidth': '220px'}),

        html.Div([
            html.Label('Temporada'),
            dcc.Dropdown(
                id='filtro-temporada',
                options=[{'label': t, 'value': t} for t in temporadas],
                multi=True,
                placeholder='Selecione uma ou mais temporadas'
            ),
        ], style={'flex': '1', 'minWidth': '220px'}),
    ], style={'display': 'flex', 'gap': '12px', 'flexWrap': 'wrap', 'marginBottom': '16px'}),

    html.Div([
        dcc.Graph(id='fig-hist-preco', style={'flex': '1'}),
        dcc.Graph(id='fig-dens-preco', style={'flex': '1'}),
    ], style={'display': 'flex', 'gap': '12px', 'flexWrap': 'wrap'}),

    html.Div([
        dcc.Graph(id='fig-scatter-preco-nota', style={'flex': '1'}),
        dcc.Graph(id='fig-regressao', style={'flex': '1'}),
    ], style={'display': 'flex', 'gap': '12px', 'flexWrap': 'wrap'}),

    html.Div([
        dcc.Graph(id='fig-heatmap', style={'flex': '1'}),
    ], style={'marginTop': '12px'}),

    html.Div([
        dcc.Graph(id='fig-top-marcas', style={'flex': '1'}),
        dcc.Graph(id='fig-pizza-materiais', style={'flex': '1'}),
    ], style={'display': 'flex', 'gap': '12px', 'flexWrap': 'wrap'}),

    html.Hr(),
    html.Small('Projeto acadêmico — Dash + Plotly | Autor: Fabio Eduardo de Jesus Junior')
], style={'maxWidth': '1200px', 'margin': '0 auto', 'padding': '16px'})


def aplicar_filtros(df_base, marcas_sel, materiais_sel, generos_sel, temporadas_sel):
    dff = df_base.copy()

    if marcas_sel:
        dff = dff[dff[COL_MARCA].isin(marcas_sel)]
    if materiais_sel:
        dff = dff[dff[COL_MATERIAL].isin(materiais_sel)]
    if generos_sel and COL_GENERO in dff.columns:
        dff = dff[dff[COL_GENERO].isin(generos_sel)]
    if temporadas_sel and COL_TEMPORADA in dff.columns:
        dff = dff[dff[COL_TEMPORADA].isin(temporadas_sel)]

    return dff


@app.callback(
    Output('fig-hist-preco', 'figure'),
    Output('fig-dens-preco', 'figure'),
    Output('fig-scatter-preco-nota', 'figure'),
    Output('fig-regressao', 'figure'),
    Output('fig-heatmap', 'figure'),
    Output('fig-top-marcas', 'figure'),
    Output('fig-pizza-materiais', 'figure'),
    Input('filtro-marca', 'value'),
    Input('filtro-material', 'value'),
    Input('filtro-genero', 'value'),
    Input('filtro-temporada', 'value'),
)
def atualizar_graficos(marcas_sel, materiais_sel, generos_sel, temporadas_sel):
    dff = aplicar_filtros(df, marcas_sel, materiais_sel, generos_sel, temporadas_sel)

    # Garantias para evitar erro em filtros que resultem em df vazio
    if dff.empty:
        vazio = go.Figure().add_annotation(text='Sem dados para os filtros selecionados', x=0.5, y=0.5, showarrow=False)
        vazio.update_layout(template='plotly_white')
        return (vazio, vazio, vazio, vazio, vazio, vazio, vazio)

    # 1) Histograma de Preço
    fig_hist = px.histogram(dff, x=COL_PRECO, nbins=30, title='Histograma do Preço', template='plotly_white')
    fig_hist.update_layout(xaxis_title='Preço (R$)', yaxis_title='Frequência')

    # 2) Densidade (aproximação com histograma normalizado)
    fig_dens = px.histogram(dff, x=COL_PRECO, nbins=40, histnorm='probability density',
                            title='Densidade do Preço (aproximação)', template='plotly_white', opacity=0.75)
    fig_dens.update_layout(xaxis_title='Preço (R$)', yaxis_title='Densidade')

    # 3) Dispersão: Preço vs Nota
    fig_scatter = px.scatter(dff, x=COL_PRECO, y=COL_NOTA, hover_data=[COL_MARCA, COL_MATERIAL],
                             title='Dispersão: Preço vs Nota', template='plotly_white', opacity=0.65)
    fig_scatter.update_layout(xaxis_title='Preço (R$)', yaxis_title='Nota')

    # 4) Regressão: Avaliações vs Qtd_Vendidos_Cod (se existir)
    if COL_VENDIDOS and COL_VENDIDOS in dff.columns:
        xcol = COL_AVALIACOES_MM if COL_AVALIACOES_MM in dff.columns else COL_AVALIACOES
        x = pd.to_numeric(dff[xcol], errors='coerce')
        y = pd.to_numeric(dff[COL_VENDIDOS], errors='coerce')
        mask = x.notna() & y.notna()
        x = x[mask]
        y = y[mask]

        fig_reg = go.Figure()
        fig_reg.add_trace(go.Scatter(x=x, y=y, mode='markers', name='Pontos', opacity=0.55))

        if len(x) >= 2:
            m, b = np.polyfit(x, y, 1)
            xs = np.linspace(x.min(), x.max(), 100)
            ys = m * xs + b
            fig_reg.add_trace(go.Scatter(x=xs, y=ys, mode='lines', name='Linha de tendência'))

        fig_reg.update_layout(
            title='Regressão: Avaliações vs Qtd_Vendidos_Cod',
            template='plotly_white',
            xaxis_title=xcol,
            yaxis_title='Qtd_Vendidos_Cod'
        )
    else:
        fig_reg = go.Figure().add_annotation(text='Coluna Qtd_Vendidos_Cod não encontrada.', x=0.5, y=0.5, showarrow=False)
        fig_reg.update_layout(template='plotly_white', title='Regressão')

    # 5) Heatmap de correlação (numéricas)
    num_cols = dff.select_dtypes(include=[np.number]).columns
    corr = dff[num_cols].corr() if len(num_cols) else None
    if corr is not None and not corr.empty:
        fig_heat = px.imshow(corr, text_auto=False, aspect='auto', title='Mapa de calor: Correlação (numéricas)',
                             color_continuous_scale='RdBu', zmin=-1, zmax=1)
        fig_heat.update_layout(template='plotly_white')
    else:
        fig_heat = go.Figure().add_annotation(text='Sem colunas numéricas suficientes para correlação.', x=0.5, y=0.5, showarrow=False)
        fig_heat.update_layout(template='plotly_white', title='Mapa de calor: Correlação')

    # 6) Barras: Top 10 marcas (por quantidade de registros)
    top_marcas = dff[COL_MARCA].value_counts().head(10).reset_index()
    top_marcas.columns = ['Marca', 'Quantidade']
    fig_bar = px.bar(top_marcas, x='Quantidade', y='Marca', orientation='h',
                     title='Top 10 Marcas (quantidade de registros)', template='plotly_white')
    fig_bar.update_layout(xaxis_title='Quantidade', yaxis_title='Marca')

    # 7) Pizza: Top 5 materiais + Outros
    vc = dff[COL_MATERIAL].value_counts()
    top5 = vc.head(5)
    outros = vc.iloc[5:].sum()
    labels = top5.index.tolist() + (['Outros'] if outros > 0 else [])
    values = top5.values.tolist() + ([outros] if outros > 0 else [])
    fig_pie = px.pie(names=labels, values=values, title='Materiais (Top 5 + Outros)')
    fig_pie.update_layout(template='plotly_white')

    return fig_hist, fig_dens, fig_scatter, fig_reg, fig_heat, fig_bar, fig_pie


if __name__ == '__main__':
    # Rode localmente: python app.py
    app.run_server(debug=False)
