import dash
from dash import dcc, html
import pandas as pd
import plotly.express as px
from dash.dependencies import Input, Output
import plotly.graph_objects as go

# Exemplo de dados
data = {
    'salario': [3500, 4500, 5000, 2500, 3000, 6000, 7000, 1500, 5500, 8000],
    'tipo_contrato': ['CLT', 'CLT', 'PJ', 'Estágio', 'Estágio', 'CLT', 'PJ', 'Estágio', 'CLT', 'PJ'],
    'ano': [2023, 2023, 2022, 2022, 2023, 2023, 2022, 2023, 2022, 2023],
    'cargo': ['Analista', 'Desenvolvedor', 'Gerente', 'Estagiário', 'Assistente', 'Analista', 'Desenvolvedor', 'Estagiário', 'Desenvolvedor', 'Gerente']
}

# Cria o DataFrame com os dados fictícios
df = pd.DataFrame(data)

# Iniciar o aplicativo Dash
app = dash.Dash(__name__)

# Layout do aplicativo
app.layout = html.Div([
    # Cabeçalho
    html.H1("Análise de Distribuição Salarial por Tipo de Contrato"),
    
    # Filtros
    html.Div([
        dcc.Dropdown(
            id='dropdown_tipo_contrato',
            options=[{'label': tipo, 'value': tipo} for tipo in df['tipo_contrato'].unique()],
            value='CLT',
            placeholder="Selecione o Tipo de Contrato",
            style={'width': '48%', 'padding': '10px'}
        ),
        dcc.Dropdown(
            id='dropdown_ano',
            options=[{'label': str(ano), 'value': ano} for ano in df['ano'].unique()],
            value=2023,
            placeholder="Selecione o Ano",
            style={'width': '48%', 'padding': '10px'}
        )
    ], style={'display': 'flex', 'justify-content': 'space-between', 'padding': '20px'}),
    
    # Gráficos
    html.Div([
        # Gráfico de barras com a média salarial por tipo de contrato
        dcc.Graph(id='grafico_media_salarial'),
        
        # Histograma de distribuição dos salários
        dcc.Graph(id='grafico_distribuicao_salarial')
    ], style={'padding': '20px'}),
    
    # Métricas principais
    html.Div([
        html.Div([
            html.H4("Média Salarial"),
            html.Div(id='metricas_media_salarial')
        ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'}),
        
        html.Div([
            html.H4("Total de Registros"),
            html.Div(id='metricas_total_registros')
        ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'})
    ], style={'display': 'flex', 'justify-content': 'space-between', 'padding': '20px'}),
    
    # Botão para baixar os dados filtrados
    html.Div([
        html.Button("Baixar Dados Filtrados", id="download_button", n_clicks=0),
        dcc.Download(id="download_data")
    ], style={'padding': '20px'})
])


# Função para atualizar os gráficos e métricas
@app.callback(
    [Output('grafico_media_salarial', 'figure'),
     Output('grafico_distribuicao_salarial', 'figure'),
     Output('metricas_media_salarial', 'children'),
     Output('metricas_total_registros', 'children'),
     Output('download_data', 'data')],
    [Input('dropdown_tipo_contrato', 'value'),
     Input('dropdown_ano', 'value'),
     Input('download_button', 'n_clicks')]
)
def atualizar_dashboard(tipo_contrato, ano, n_clicks):
    # Filtra os dados com base nas seleções
    df_filtrado = df[(df['tipo_contrato'] == tipo_contrato) & (df['ano'] == ano)]
    
    # Gráfico de barras: Média Salarial por Tipo de Contrato
    media_salarial_por_contrato = df_filtrado.groupby('tipo_contrato')['salario'].mean().reset_index()
    fig_media_salarial = px.bar(media_salarial_por_contrato, x='tipo_contrato', y='salario', 
                                title='Média Salarial por Tipo de Contrato', 
                                labels={'salario': 'Média Salarial', 'tipo_contrato': 'Tipo de Contrato'})
    
    # Gráfico de histograma: Distribuição Salarial
    fig_distribuicao_salarial = px.histogram(df_filtrado, x='salario', nbins=10, 
                                              title='Distribuição Salarial', 
                                              labels={'salario': 'Salário'})
    
    # Métricas
    media_salarial = df_filtrado['salario'].mean()
    total_registros = len(df_filtrado)
    
    # Exibir as métricas
    metricas_media_salarial = f'R${media_salarial:,.2f}'
    metricas_total_registros = f'{total_registros} registros'
    
    # Preparar os dados para download
    if n_clicks > 0:
        return fig_media_salarial, fig_distribuicao_salarial, metricas_media_salarial, metricas_total_registros, \
               dict(content=df_filtrado.to_csv(index=False), filename="dados_filtrados.csv")
    
    return fig_media_salarial, fig_distribuicao_salarial, metricas_media_salarial, metricas_total_registros, \
           dash.no_update


# Executa o servidor
if __name__ == '__main__':
    app.run(debug=True)
