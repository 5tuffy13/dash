from dash import Dash, html, dcc, Input, Output
import plotly.express as px
import pandas as pd

df = px.data.gapminder()

app = Dash(__name__)
server = app.server

available_countries = df['country'].unique()
numeric_columns = ['lifeExp', 'pop', 'gdpPercap']
available_years = df['year'].unique()

app.layout = html.Div([
    html.H1("Gapminder Dashboard: Анализ стран мира", style={'textAlign': 'center', 'fontFamily': 'Arial'}),

    html.Div([
        html.H3("1. Динамика показателей по странам (Линейный график)"),
        
        html.Label("Выберите страны:"),
        dcc.Dropdown(
            id='country-dropdown',
            options=[{'label': c, 'value': c} for c in available_countries],
            value=['Canada', 'United States', 'Germany'],
            multi=True
        ),
        
        html.Label("Выберите меру для оси Y:"),
        dcc.Dropdown(
            id='yaxis-line-dropdown',
            options=[{'label': col, 'value': col} for col in numeric_columns],
            value='lifeExp',
            clearable=False
        ),
        
        dcc.Graph(id='line-chart')
    ], style={'padding': '20px', 'border': '1px solid #ccc', 'marginBottom': '20px', 'borderRadius': '5px'}),

    html.Div([
        html.H3("Фильтр по году (для диаграмм ниже)"),
        dcc.Slider(
            id='year-slider',
            min=df['year'].min(),
            max=df['year'].max(),
            step=None,
            marks={str(year): str(year) for year in available_years},
            value=df['year'].max()
        )
    ], style={'padding': '20px', 'border': '1px solid #ccc', 'marginBottom': '20px', 'backgroundColor': '#f9f9f9', 'borderRadius': '5px'}),

    html.Div([
        html.H3("2. Взаимосвязь показателей (Пузырьковая диаграмма)"),
        html.Div([
            html.Div([
                html.Label("Ось X:"),
                dcc.Dropdown(id='xaxis-bubble', options=[{'label': c, 'value': c} for c in numeric_columns], value='gdpPercap', clearable=False)
            ], style={'width': '32%', 'display': 'inline-block'}),
            
            html.Div([
                html.Label("Ось Y:"),
                dcc.Dropdown(id='yaxis-bubble', options=[{'label': c, 'value': c} for c in numeric_columns], value='lifeExp', clearable=False)
            ], style={'width': '32%', 'display': 'inline-block', 'marginLeft': '2%'}),
            
            html.Div([
                html.Label("Размер (Радиус):"),
                dcc.Dropdown(id='size-bubble', options=[{'label': c, 'value': c} for c in numeric_columns], value='pop', clearable=False)
            ], style={'width': '32%', 'display': 'inline-block', 'marginLeft': '2%'}),
        ]),
        
        dcc.Graph(id='bubble-chart')
    ], style={'padding': '20px', 'border': '1px solid #ccc', 'marginBottom': '20px', 'borderRadius': '5px'}),

    html.Div([
        html.Div([
            html.H3("3. Топ-15 стран по популяции"),
            dcc.Graph(id='top15-chart')
        ], style={'width': '48%', 'display': 'inline-block'}),
        
        html.Div([
            html.H3("4. Популяция по континентам"),
            dcc.Graph(id='pie-chart')
        ], style={'width': '48%', 'display': 'inline-block', 'float': 'right'}),
    ], style={'padding': '20px', 'border': '1px solid #ccc', 'borderRadius': '5px', 'overflow': 'hidden'})
], style={'fontFamily': 'Arial, sans-serif', 'maxWidth': '1200px', 'margin': '0 auto'})

@app.callback(
    Output('line-chart', 'figure'),
    Input('country-dropdown', 'value'),
    Input('yaxis-line-dropdown', 'value')
)
def update_line_chart(countries, y_col):
    if not countries:
        return px.line(title="Пожалуйста, выберите хотя бы одну страну")
    dff = df[df['country'].isin(countries)]
    fig = px.line(dff, x='year', y=y_col, color='country', title=f"Динамика {y_col} по годам")
    return fig

@app.callback(
    Output('bubble-chart', 'figure'),
    Input('year-slider', 'value'),
    Input('xaxis-bubble', 'value'),
    Input('yaxis-bubble', 'value'),
    Input('size-bubble', 'value')
)
def update_bubble_chart(year, x_col, y_col, size_col):
    dff = df[df['year'] == year]
    log_x = True if x_col == 'gdpPercap' else False
    fig = px.scatter(dff, x=x_col, y=y_col, size=size_col, color='continent',
                     hover_name='country', log_x=log_x, size_max=55,
                     title=f"Зависимость {y_col} от {x_col} ({year})")
    return fig

@app.callback(
    Output('top15-chart', 'figure'),
    Input('year-slider', 'value')
)
def update_top15_chart(year):
    dff = df[df['year'] == year]
    dff_top15 = dff.nlargest(15, 'pop').sort_values('pop', ascending=True)
    fig = px.bar(dff_top15, x='pop', y='country', orientation='h', color='continent',
                 title=f"Топ-15 стран ({year})")
    return fig

@app.callback(
    Output('pie-chart', 'figure'),
    Input('year-slider', 'value')
)
def update_pie_chart(year):
    dff = df[df['year'] == year]
    fig = px.pie(dff, values='pop', names='continent', title=f"Доля населения по континентам ({year})")
    return fig

if __name__ == '__main__':
    app.run(debug=True)