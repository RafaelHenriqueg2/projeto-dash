from pathlib import Path

from dash import Dash, Input, Output, dcc, html
import plotly.express as px
import plotly.graph_objects as go

from preprocessamento import preparar_dados


FINALIDADES = {
    "car": "Veículo",
    "credit card": "Cartão de crédito",
    "debt consolidation": "Consolidação de dívidas",
    "educational": "Educação",
    "home improvement": "Reforma residencial",
    "house": "Imóvel",
    "major purchase": "Compra de alto valor",
    "medical": "Despesas médicas",
    "moving": "Mudança",
    "other": "Outras finalidades",
    "renewable energy": "Energia renovável",
    "small business": "Pequeno negócio",
    "vacation": "Viagem",
    "wedding": "Casamento",
}
SITUACOES = {
    "fully paid": "Quitado",
    "charged off": "Baixado como perda",
    "current": "Em andamento",
}
CORES_SITUACAO = {
    "Quitado": "#087b66",
    "Baixado como perda": "#b35a32",
    "Em andamento": "#667893",
}
COR_PRINCIPAL = "#087b66"
TITULOS = {
    "volume": "Volume concedido por mês",
    "finalidades": "Principais finalidades",
    "juros": "Distribuição das taxas de juros",
    "situacao": "Situação de pagamento",
}
FONTE = "https://www.kaggle.com/datasets/imsparsh/lending-club-loan-dataset-2007-2011"

# Cada processo carrega e limpa o CSV uma vez, antes de atender os filtros.
pasta_dados = Path(__file__).resolve().parent / "data"
df = preparar_dados(pasta_dados / "dataset_original.csv")
df["finalidade"] = df["finalidade"].replace(FINALIDADES)
df["situacao"] = df["situacao"].replace(SITUACOES)
ANO_MIN, ANO_MAX = int(df["ano"].min()), int(df["ano"].max())


def numero(valor, casas=0):
    return f"{valor:,.{casas}f}".translate(str.maketrans(",.", ".,"))


def cartao(label, identificador, unidade):
    return html.Div(
        [
            html.H3(label, className="kpi-label"),
            html.P(id=identificador, className="kpi-value"),
            html.P(unidade, className="kpi-note"),
        ],
        className="kpi",
    )


def painel(identificador):
    return html.Div(
        dcc.Graph(
            id=identificador, responsive=True,
            config={"displayModeBar": False, "scrollZoom": False},
        ),
        className="chart-card",
    )


app = Dash(__name__, title="Panorama de crédito | Lending Club", update_title=None)
app.index_string = app.index_string.replace('<html>', '<html lang="pt-BR">', 1)
server = app.server

app.layout = html.Div([
    html.Header(
        html.Div([
            html.P("Lending Club · 2007–2011", className="eyebrow"),
            html.H1("Panorama de crédito"),
            html.P(
                "Explore o volume de empréstimos, as taxas de juros e a situação dos pagamentos.",
                className="hero-description",
            ),
            html.A("Fonte dos dados no Kaggle", href=FONTE, className="source-link"),
        ], className="wrap hero-content"),
        className="hero",
    ),
    html.Main([
        html.Section([
            html.H2("Filtrar empréstimos"),
            html.Div([
                html.Div([
                    html.Label("Ano de concessão", htmlFor="filtro-ano"),
                    dcc.RangeSlider(
                        id="filtro-ano", min=ANO_MIN, max=ANO_MAX, step=1,
                        marks={ano: str(ano) for ano in range(ANO_MIN, ANO_MAX + 1)},
                        value=[ANO_MIN, ANO_MAX], allowCross=False, updatemode="mouseup",
                    ),
                ], className="filter-field period-field"),
                html.Div([
                    html.Label("Finalidade", htmlFor="filtro-finalidade"),
                    dcc.Dropdown(
                        id="filtro-finalidade", options=sorted(df["finalidade"].unique()),
                        multi=True, placeholder="Todas as finalidades",
                    ),
                ], className="filter-field"),
                html.Div([
                    html.Label("Classificação de crédito", htmlFor="filtro-classificacao"),
                    dcc.Dropdown(
                        id="filtro-classificacao",
                        options=sorted(df["classificacao_credito"].unique()),
                        multi=True, placeholder="Todas as classificações",
                    ),
                ], className="filter-field"),
            ], className="filter-grid"),
            html.P(id="resumo-filtros", className="selection-note", role="status"),
        ], className="filter-card"),
        html.Section([
            html.H2("Resumo do período"),
            html.Div([
                cartao("Empréstimos", "kpi-quantidade", "Contratos no recorte"),
                cartao("Volume concedido", "kpi-volume", "Soma dos valores contratados"),
                cartao("Valor médio", "kpi-valor-medio", "Por empréstimo"),
                cartao("Juros médios", "kpi-juros", "Média simples das taxas"),
            ], className="kpi-grid"),
        ], className="dashboard-section"),
        html.Section([
            html.H2("Evolução e perfil dos empréstimos"),
            html.Div([
                painel("grafico-volume"),
                painel("grafico-situacao"),
                painel("grafico-finalidades"),
                painel("grafico-juros"),
            ], className="chart-grid"),
        ], className="dashboard-section"),
    ], className="wrap main-content"),
    html.Footer(
        html.Div("Dados históricos de empréstimos nos Estados Unidos · Valores em dólares (USD)",
                 className="wrap"),
        className="footer",
    ),
])


def estilizar(figura, titulo):
    figura.update_layout(
        template="plotly_white", title=dict(text=titulo, x=0.02, xanchor="left", y=0.96),
        title_font=dict(size=18, color="#102b28", family="Segoe UI, sans-serif"),
        font=dict(size=12, color="#425956", family="Segoe UI, sans-serif"),
        margin=dict(l=18, r=20, t=55, b=15),
        paper_bgcolor="white", plot_bgcolor="white", separators=",.",
        hoverlabel=dict(bgcolor="white", font_color="#102b28"),
    )
    figura.update_xaxes(automargin=True, gridcolor="#e9efed")
    figura.update_yaxes(automargin=True, gridcolor="#e9efed")
    return figura


def figura_vazia(titulo):
    figura = estilizar(go.Figure(), titulo)
    figura.update_xaxes(visible=False)
    figura.update_yaxes(visible=False)
    figura.add_annotation(
        x=0.5, y=0.54, xref="paper", yref="paper",
        text="Sem dados para este recorte", showarrow=False,
    )
    return figura


def grafico_volume(dados):
    mensal = dados.resample("MS", on="data_concessao")["valor_emprestimo"].sum().reset_index()
    volume = px.line(
        mensal, x="data_concessao", y="valor_emprestimo", markers=True,
        labels={"data_concessao": "Mês de concessão", "valor_emprestimo": "Volume (US$)"},
        color_discrete_sequence=[COR_PRINCIPAL],
    )
    volume.update_traces(
        marker_size=5, line_width=3, fill="tozeroy", fillcolor="rgba(8,123,102,0.10)",
        hovertemplate="%{x|%m/%Y}<br>US$ %{y:,.0f}<extra></extra>",
    )
    volume.update_xaxes(tickformat="%m/%Y", showgrid=False)
    volume.update_yaxes(rangemode="tozero", separatethousands=True)
    return estilizar(volume, TITULOS["volume"])


def grafico_finalidades(dados):
    mais_frequentes = dados["finalidade"].value_counts().head(6)
    finalidades_top = mais_frequentes.rename("quantidade").reset_index()
    barras = px.bar(
        finalidades_top, x="quantidade", y="finalidade", orientation="h",
        labels={"quantidade": "Empréstimos", "finalidade": "Finalidade"},
        color_discrete_sequence=[COR_PRINCIPAL],
    )
    barras.update_traces(hovertemplate="%{y}<br>%{x:,} empréstimos<extra></extra>")
    barras.update_yaxes(autorange="reversed")
    barras.update_xaxes(separatethousands=True)
    return estilizar(barras, TITULOS["finalidades"])


def grafico_juros(dados):
    juros = px.histogram(
        dados, x="taxa_juros_pct", nbins=20,
        labels={"taxa_juros_pct": "Taxa de juros (%)"},
        color_discrete_sequence=["#2b847c"],
    )
    juros.update_traces(hovertemplate="Taxa: %{x}%<br>%{y:,} empréstimos<extra></extra>")
    juros.update_layout(bargap=0.08)
    juros.update_yaxes(title_text="Empréstimos", separatethousands=True)
    juros.update_xaxes(showgrid=False)
    return estilizar(juros, TITULOS["juros"])


def grafico_situacao(dados):
    situacoes = dados["situacao"].value_counts().rename("quantidade").reset_index()
    pagamento = px.pie(
        situacoes, names="situacao", values="quantidade", hole=0.65, color="situacao",
        color_discrete_map=CORES_SITUACAO,
        labels={"situacao": "Situação", "quantidade": "Empréstimos"},
    )
    pagamento.update_traces(
        textinfo="percent", textposition="inside", textfont_color="white",
        marker=dict(line=dict(color="white", width=2)),
        hovertemplate="%{label}<br>%{value:,} empréstimos (%{percent})<extra></extra>",
    )
    pagamento.update_layout(
        legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.055, yanchor="top"),
        uniformtext_minsize=11, uniformtext_mode="hide",
    )
    return estilizar(pagamento, TITULOS["situacao"])


@app.callback(
    Output("kpi-quantidade", "children"),
    Output("kpi-volume", "children"),
    Output("kpi-valor-medio", "children"),
    Output("kpi-juros", "children"),
    Output("resumo-filtros", "children"),
    Output("grafico-volume", "figure"),
    Output("grafico-finalidades", "figure"),
    Output("grafico-juros", "figure"),
    Output("grafico-situacao", "figure"),
    Input("filtro-ano", "value"),
    Input("filtro-finalidade", "value"),
    Input("filtro-classificacao", "value"),
)
def atualizar_dashboard(anos, finalidades, classificacoes):
    # Começa pelo período e aplica os outros filtros quando há seleção.
    inicio, fim = anos
    dff = df.loc[df["ano"].between(inicio, fim)].copy()
    if finalidades:
        dff = dff.loc[dff["finalidade"].isin(finalidades)]
    if classificacoes:
        dff = dff.loc[dff["classificacao_credito"].isin(classificacoes)]

    if dff.empty:
        graficos_vazios = [figura_vazia(titulo) for titulo in TITULOS.values()]
        return (
            "0", "US$ 0", "—", "—", "Nenhum empréstimo neste recorte. Ajuste os filtros.",
            *graficos_vazios,
        )

    quantidade = len(dff)
    valor_total = dff["valor_emprestimo"].sum()
    valor_medio = dff["valor_emprestimo"].mean()
    juros_medios = dff["taxa_juros_pct"].mean()
    percentual_da_base = 100 * quantidade / len(df)

    return (
        numero(quantidade),
        f"US$ {numero(valor_total)}",
        f"US$ {numero(valor_medio, 2)}",
        f"{numero(juros_medios, 2)}%",
        f"{numero(quantidade)} de {numero(len(df))} empréstimos · "
        f"{numero(percentual_da_base, 1)}% da base",
        grafico_volume(dff),
        grafico_finalidades(dff),
        grafico_juros(dff),
        grafico_situacao(dff),
    )


if __name__ == "__main__":
    app.run()
