import dash
import dash_bootstrap_components as dbc
from dash import Input, Output, dcc, html
import plotly.express as px
from dash import Dash, html, Input, Output, dash_table
import pandas as pd
from dash.dependencies import Input, Output, State
import plotly.graph_objects as go
import datetime
from urllib.parse import urlparse
from dash_auth import BasicAuth

df = pd.read_csv("./final_to.csv")
urls = df['url']
sites = [urlparse(url).netloc.replace('www.', '').replace('.com', '') for url in urls]
df = df[['article', 'date', 'target']]
df = pd.concat([df, pd.DataFrame(sites, columns=['site'])], axis=1)

app = dash.Dash(external_stylesheets=[dbc.themes.BOOTSTRAP])

app.config.suppress_callback_exceptions = True

# the styles for the main content position it to the right of the sidebar and
# add some padding.
CONTENT_STYLE = {
    "margin-left": "18rem",
    "padding-right": "2rem",
    "padding": "2rem 1rem",
    
}

SIDEBAR_STYLE = {
    "position": "fixed",
    "top": 0,
    "left": 0,
    "bottom": 0,
    "width": "16rem",
    "padding": "2rem 1rem",
    "background-color": "#f8f9fa",
    "display": "flex",
    "flex-direction": "column",
}

sidebar = html.Div(
    [
        html.Img(src="./assets/icon.png", className="logo", alt="logo", width="100%"),
        html.Hr(),
        html.P("Experience nos sentiment", className="lead"),
        dbc.Nav(
            [
                dbc.NavLink("Accueil", href="/", active="exact"),
                dbc.NavLink("Données", href="/Data", active="exact"),
                dbc.NavLink("Modèle", href="/Model", active="exact"),
            ],
            vertical=True,
            pills=True,
        ),
    ],
    style=SIDEBAR_STYLE,
)

content = html.Div(id="page-content", style=CONTENT_STYLE)

VALID_USERNAME_PASSWORD_PAIRS = [
    ['username1', 'password1'],
    ['username2', 'password2']
    # Add more username-password pairs as needed
]

auth = BasicAuth(app, VALID_USERNAME_PASSWORD_PAIRS)

login_page = html.Div(
    [
        html.H2("Login"),
        dcc.Input(id="username-input", type="text", placeholder="Username"),
        dcc.Input(id="password-input", type="password", placeholder="Password"),
        html.Button("Login", id="login-button", n_clicks=0),
        html.Div(id="login-error")
    ],
    style={"height": "100vh", "display": "flex", "flex-direction": "column", "align-items": "center", "justify-content": "center"}
)

app.layout = html.Div([dcc.Location(id="url"), dcc.Store(id="logged-in"), sidebar, html.Div(id="content-container", children=[login_page, content])])

def generate_main_graph():
    df = pd.read_csv("./final_to.csv")
    df['date'] = pd.to_datetime(df['date'])
    
    grouped_df = df.groupby(['date', 'target']).size().reset_index(name='count')
    pivoted_df = grouped_df.pivot(index='date', columns='target', values='count')
    pivoted_df.columns = ['positive_count', 'negative_count']
    pivoted_df = pivoted_df.fillna(0)
    pivoted_df = pivoted_df.cumsum()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=pivoted_df.index, y=pivoted_df['positive_count'], name='Positive', mode='lines+markers'))
    fig.add_trace(go.Scatter(x=pivoted_df.index, y=pivoted_df['negative_count'], name='Negative', mode='lines+markers'))
    
    fig.update_layout(
        title='Sentiment Analysis Over Time',
        xaxis_title='Date',
        yaxis_title='Count',
        legend_title='Sentiment',
    )
    
    return dcc.Graph(figure=fig)

@app.callback(
    Output("content-container", "children"),
    Output("logged-in", "data"),
    Input("login-button", "n_clicks"),
    State("username-input", "value"),
    State("password-input", "value")
)
def login(n_clicks, username, password):
    if n_clicks > 0:
        for pair in VALID_USERNAME_PASSWORD_PAIRS:
            if username == pair[0] and password == pair[1]:
                return [sidebar, content], True
        return [login_page], False
    return [login_page], None

@app.callback(Output("page-content", "children"), [Input("url", "pathname"), Input("logged-in", "data")])
def render_page_content(pathname, logged_in):
    if logged_in:
        if pathname == "/":
            return [
                html.H1("Accueil"),
                generate_main_graph()
            ]
        elif pathname == "/Data":
            return [
                html.H1("Données"),
                dash_table.DataTable(
                    id='table',
                    columns=[{"name": i, "id": i} for i in df.columns],
                    data=df.to_dict('records'),
                    page_size=10
                )
            ]
        elif pathname == "/Model":
            return [
                html.H1("Modèle"),
                html.P("Model page content here...")
            ]
        else:
            return html.Div([html.H1("404: Not found", className="text-danger"), html.Hr(), html.P(f"The pathname {pathname} was not recognized...")], className="p-3 bg-light rounded-3")
    else:
        return []

if __name__ == '__main__':
    app.run_server(debug=True)
