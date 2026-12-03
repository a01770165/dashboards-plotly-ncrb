from pathlib import Path
import pandas as pd
import numpy as np
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

ruta = Path(__file__).resolve().parent
archivo = next(iter(sorted(ruta.glob('NCRB_Crime_Analysis_2017_2022_with_25Crime_categories_Districtwise*.csv'))), None)
if archivo is None:
    raise FileNotFoundError('No se encontró el CSV del proyecto.')
df = pd.read_csv(archivo)
delitos=df.columns[6:]
df['total']=df[delitos].sum(axis=1)
nombres={
    'murder_homicide':'Homicidio',
    'rape_sexual_violence':'Violación',
    'attempted_rape':'Intento de violación',
    'assault_modesty':'Agresión al pudor',
    'kidnapping_abduction':'Secuestro y rapto',
    'kidnapping_ransom':'Secuestro por rescate',
    'human_trafficking':'Trata de personas',
    'crimes_against_children':'Contra menores',
    'pocso_crimes':'Abuso sexual infantil',
    'cruelty_domestic_violence':'Violencia doméstica',
    'dowry_crimes':'Delitos por dote',
    'acid_attack':'Ataque con ácido',
    'suicide_abetment':'Inducción al suicidio',
    'hurt_grievous_hurt':'Lesiones graves',
    'juvenile_crimes':'Delitos de menores',
    'cybercrime':'Ciberdelito',
    'cyber_fraud':'Fraude cibernético',
    'identity_privacy_crimes':'Robo de identidad',
    'cyber_harassment_threats':'Acoso en línea',
    'online_sexual_obscene_crimes':'Contenido sexual en línea',
    'cheating_fraud':'Estafa y fraude',
    'theft_property_crimes':'Robo',
    'forgery_counterfeiting':'Falsificación',
    'immoral_traffic_prostitution':'Explotación sexual',
    'other_ipc_special_laws':'Otros delitos'
}
ciber=['cybercrime', 'cyber_fraud', 'identity_privacy_crimes', 'cyber_harassment_threats', 'online_sexual_obscene_crimes']
mujeres=['rape_sexual_violence', 'attempted_rape', 'assault_modesty', 'cruelty_domestic_violence', 'dowry_crimes', 'acid_attack']
df['Contra mujeres']=df[mujeres].sum(axis=1)
df['Contra menores']=df['crimes_against_children']
df['Cibernéticos']=df[ciber].sum(axis=1)
PRIMARIO='#7A1F3D'
GRIS='#C8C8C8'

monocromatico=['#EBD1D9', '#D09AAC', '#AF617B', '#8E3452', '#7A1F3D', '#5C172E', '#3D101F']
complementario=['#7A1F3D', '#1F7A5C']
analogo=['#9C2C88', '#7A1F3D', '#C4552E']
triadico=['#7A1F3D', '#9BC45A', '#2B55A8']
divergente=['#1F7A5C', '#F7F7F7', '#7A1F3D']

def crear_graficas(df):
    anual=df.groupby('year')['total'].sum().reset_index()

    fig1=px.line(anual, x='year', y='total', markers=True,
                 title='Delitos registrados por año',
                 labels={'year':'Año', 'total':'Delitos registrados'},
                 color_discrete_sequence=[PRIMARIO])
    fig1.update_traces(line_width=3, marker_size=10, hovertemplate='Año %{x}<br>%{y:,.0f} delitos<extra></extra>')
    if 2020 in anual['year'].values:
        fig1.add_annotation(x=2020, y=anual.loc[anual['year']==2020,'total'].iloc[0], text='2020, año de la pandemia', showarrow=True, arrowhead=2, ay=-40)
    fig1.update_layout(template='plotly_white')
    estados=df.groupby('state_name')['total'].sum().reset_index()
    top10=estados.nlargest(10, 'total').sort_values('total')

    fig2=px.bar(top10, x='total', y='state_name', orientation='h',
                color='total', color_continuous_scale=monocromatico,
                title='Los 10 estados con más delitos del periodo seleccionado',
                labels={'state_name':'Estado', 'total':'Delitos registrados'})
    fig2.update_traces(hovertemplate='%{y}<br>%{x:,.0f} delitos<extra></extra>')
    fig2.update_layout(template='plotly_white', coloraxis_showscale=False)
    categorias=df[delitos].sum().reset_index()
    categorias.columns=['delito', 'casos']
    categorias=categorias[categorias['delito']!='other_ipc_special_laws']
    categorias['tipo']=np.where(categorias['delito'].isin(ciber), 'Cibernético', 'Otro tipo')
    categorias['delito']=categorias['delito'].map(nombres)
    categorias=categorias.sort_values('casos')

    fig3=px.bar(categorias, x='casos', y='delito', orientation='h', color='tipo',
                color_discrete_map={'Cibernético':complementario[1], 'Otro tipo':monocromatico[2]},
                title='Casos por tipo de delito del periodo seleccionado',
                labels={'delito':'Delito', 'casos':'Casos', 'tipo':'Tipo'}, height=650)
    fig3.update_traces(hovertemplate='%{y}<br>%{x:,.0f} casos<extra></extra>')
    fig3.update_layout(template='plotly_white', yaxis={'categoryorder':'total ascending'})
    ciber_anual=df.groupby('year')[['cybercrime', 'cyber_fraud', 'online_sexual_obscene_crimes']].sum().reset_index()
    ciber_anual=ciber_anual.melt(id_vars='year', var_name='delito', value_name='casos')
    ciber_anual['delito']=ciber_anual['delito'].map(nombres)

    fig4=px.line(ciber_anual, x='year', y='casos', color='delito', markers=True,
                 color_discrete_sequence=analogo,
                 title='Crecimiento de los delitos cibernéticos',
                 labels={'year':'Año', 'casos':'Casos', 'delito':'Delito'})
    fig4.update_traces(line_width=3, hovertemplate='%{x}<br>%{y:,.0f} casos')
    fig4.update_layout(template='plotly_white')
    grupos=df.groupby('year')[['Contra mujeres', 'Contra menores', 'Cibernéticos']].sum().reset_index()
    grupos=grupos.melt(id_vars='year', var_name='grupo', value_name='casos')

    fig5=px.area(grupos, x='year', y='casos', color='grupo',
                 color_discrete_sequence=triadico,
                 title='Delitos contra mujeres, contra menores y cibernéticos',
                 labels={'year':'Año', 'casos':'Casos', 'grupo':'Grupo'})
    fig5.update_traces(hovertemplate='%{x}<br>%{y:,.0f} casos')
    fig5.update_layout(template='plotly_white')
    fig6=px.treemap(estados, path=['state_name'], values='total',
                    color='total', color_continuous_scale=monocromatico,
                    title='Peso de cada estado en el total de delitos')
    fig6.update_traces(hovertemplate='%{label}<br>%{value:,.0f} delitos<br>%{percentRoot:.1%} del total<extra></extra>')
    fig6.update_layout(coloraxis_showscale=False)
    d22=df[df['year']==df['year'].max()]

    fig7=px.histogram(d22, x='total', nbins=60, marginal='rug',
                      hover_data=['district_name', 'state_name'],
                      color_discrete_sequence=[PRIMARIO],
                      title='Cuántos delitos registra cada distrito en el último año seleccionado',
                      labels={'total':'Delitos registrados en el distrito'})
    fig7.update_layout(template='plotly_white', yaxis_title='Número de distritos', bargap=0.05)
    top5=estados.nlargest(5, 'total')['state_name']
    d22=d22.copy()
    d22['estado']=np.where(d22['state_name'].isin(top5), 'Top 5 estados', 'Resto del país')

    fig8=px.scatter(d22, x='cheating_fraud', y='Cibernéticos', color='estado',
                    marginal_x='rug', marginal_y='rug',
                    hover_name='district_name', hover_data=['state_name'],
                    color_discrete_map={'Top 5 estados':PRIMARIO, 'Resto del país':complementario[1]},
                    opacity=0.7,
                    title='Estafas contra delitos cibernéticos por distrito en el último año seleccionado',
                    labels={'cheating_fraud':'Estafa y fraude', 'Cibernéticos':'Delitos cibernéticos', 'estado':'Grupo', 'state_name':'Estado'})
    fig8.update_layout(template='plotly_white')
    fig9=px.box(df, x='year', y='total', log_y=False,
                 hover_data=['district_name', 'state_name'],
                 color_discrete_sequence=[monocromatico[3]],
                 title='Delitos por distrito en cada año',
                 labels={'year':'Año', 'total':'Delitos registrados', 'district_name':'Distrito', 'state_name':'Estado'})
    fig9.update_layout(template='plotly_white')
    indice=df.groupby('year')[delitos].sum()
    indice=indice/indice.iloc[0].replace(0, np.nan)*100
    indice=indice.rename(columns=nombres).T

    fig10=px.imshow(indice, text_auto='.0f', aspect='auto',
                    color_continuous_scale=divergente, color_continuous_midpoint=100,
                    title='Cambio de cada delito respecto al primer año seleccionado (base 100)',
                    labels={'x':'Año', 'y':'Delito', 'color':'Índice'}, height=750)
    fig10.update_layout(template='plotly_white')
    return [fig1, fig2, fig3, fig4, fig5, fig6, fig7, fig8, fig9, fig10]

app = Dash(__name__)
app.title = 'Dashboard NCRB'
anios = sorted(df['year'].unique().tolist())
estados_disponibles = sorted(df['state_name'].unique().tolist())

def indicador(titulo, valor):
    return html.Div([html.Div(titulo, style={'color': '#555'}),
                     html.H2(valor, style={'color': PRIMARIO, 'margin': '8px 0'})],
                    style={'background': 'white', 'padding': '18px', 'borderRadius': '10px', 'flex': '1', 'minWidth': '180px'})

app.layout = html.Div([
    html.Div([html.H1('Análisis de delitos en India | NCRB', style={'margin': '0'}),
              html.P('2017–2022 · Gerardo y Emilio Ramírez', style={'marginBottom': '0'})],
             style={'background': PRIMARIO, 'color': 'white', 'padding': '24px', 'borderRadius': '12px'}),
    html.Div([html.Label('Estado'),
              dcc.Dropdown(id='estado', options=[{'label':'Todos los estados','value':'todos'}]+[{'label':e,'value':e} for e in estados_disponibles], value='todos', clearable=False),
              html.Br(), html.Label('Periodo'),
              dcc.RangeSlider(id='periodo', min=min(anios), max=max(anios), step=1, marks={a:str(a) for a in anios}, value=[min(anios),max(anios)])],
             style={'background': 'white', 'padding': '20px', 'margin': '16px 0', 'borderRadius': '10px'}),
    html.Div(id='indicadores', style={'display':'flex','gap':'12px','flexWrap':'wrap'}),
    html.P('Los totales son sumas de las categorías del dataset; pueden existir categorías superpuestas. No representan tasas por habitante.'),
    html.Div(id='graficas', style={'display':'grid','gridTemplateColumns':'repeat(auto-fit, minmax(min(100%, 520px), 1fr))','gap':'16px'})
], style={'fontFamily':'Arial, sans-serif','background':'#f4f4f6','padding':'20px','maxWidth':'1500px','margin':'auto'})

@app.callback(Output('indicadores','children'), Output('graficas','children'), Input('estado','value'), Input('periodo','value'))
def actualizar(estado, periodo):
    filtrado = df[df['year'].between(*periodo)].copy()
    if estado != 'todos':
        filtrado = filtrado[filtrado['state_name']==estado]
    if filtrado.empty:
        return [], [html.P('No hay registros para estos filtros.')]
    tarjetas = [indicador('Suma de categorías', f"{filtrado['total'].sum():,.0f}"),
                indicador('Estados', str(filtrado['state_name'].nunique())),
                indicador('Suma de categorías cibernéticas', f"{filtrado['Cibernéticos'].sum():,.0f}")]
    graficas = [dcc.Graph(figure=f, config={'displaylogo':False}, style={'background':'white','borderRadius':'10px','minWidth':0}) for f in crear_graficas(filtrado)]
    return tarjetas, graficas

if __name__ == '__main__':
    app.run(debug=False)
