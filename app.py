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
import dash_auth


VALID_USERNAME_PASSWORD_PAIRS = {
    'hello': 'world'
}


df = pd.read_csv("./final_to.csv")
urls = df['url']
sites = [urlparse(url).netloc.replace('www.', '').replace('.com', '') for url in urls]
df = df[['article', 'date', 'target']]
df = pd.concat([df, pd.DataFrame(sites, columns=['site'])], axis=1)

app = dash.Dash(external_stylesheets=[dbc.themes.BOOTSTRAP])
auth = dash_auth.BasicAuth(
    app,
    VALID_USERNAME_PASSWORD_PAIRS
)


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
    className="navigation",
    style=SIDEBAR_STYLE,
)

content = html.Div(id="page-content", style=CONTENT_STYLE)

app.layout = html.Div([dcc.Location(id="url"), sidebar, content])



def generate_main_graph():
    df = pd.read_csv("./final_to.csv")
    df['date'] = pd.to_datetime(df['date'])
    
    grouped_df = df.groupby(['date', 'target']).size().reset_index(name='count')
    pivoted_df = grouped_df.pivot(index='date', columns='target', values='count')
    pivoted_df.columns = ['positive_count', 'negative_count']
    pivoted_df = pivoted_df.fillna(1)
    pivoted_df = pivoted_df.reset_index()
    pivoted_df = pivoted_df[(pivoted_df['positive_count'] != 1) | (pivoted_df['negative_count'] != 0)]
    
    pivoted_df['date'] = pd.to_datetime(pivoted_df['date'])
    pivoted_df['negative_count'] = pivoted_df['negative_count'].astype(int)
    pivoted_df['positive_count'] = pivoted_df['positive_count'].astype(int)
    pivoted_df['year'] = pivoted_df['date'].dt.year
    grouped_df = pivoted_df.groupby('year').sum()
    
    x_data = grouped_df.index.tolist()
    y_data1 = grouped_df['positive_count'].tolist()
    y_data2 = grouped_df['negative_count'].tolist()
    
    fig = go.Figure()
    fig.add_trace(go.Bar(x=x_data, y=y_data1, name='Positive', marker=dict(color='rgba(50, 171, 96, 0.7)')))
    fig.add_trace(go.Bar(x=x_data, y=y_data2, name='Negative', marker=dict(color='rgba(219, 64, 82, 0.7)')))

    fig.update_layout(title="L'image d'OCP Safi en fonction des années", xaxis_title='Year', yaxis_title='Count', bargap=0.1)

    return dcc.Graph(figure=fig, style={'height': '88vh'})

# def generate_main_graph_1():
#     df = pd.read_csv("./final_to.csv")
#     df['date'] = pd.to_datetime(df['date'])
    
#     grouped_df = df.groupby(['date', 'target']).size().reset_index(name='count')
#     pivoted_df = grouped_df.pivot(index='date', columns='target', values='count')
#     pivoted_df.columns = ['positive_count', 'negative_count']
#     pivoted_df = pivoted_df.fillna(1)
#     pivoted_df = pivoted_df.cumsum()
    
#     fig = go.Figure()
#     fig.add_trace(go.Scatter(x=pivoted_df.index, y=pivoted_df['positive_count'], name='Positive', mode='lines+markers'))
#     fig.add_trace(go.Scatter(x=pivoted_df.index, y=pivoted_df['negative_count'], name='Negative', mode='lines+markers'))
    
#     fig.update_layout(
#         title='Sentiment Analysis Over Time',
#         xaxis_title='Date',
#         yaxis_title='Count',
#         legend_title='Sentiment',
#     )
    
#     return dcc.Graph(figure=fig, style={'height': '88vh'})



def generate_side1_graph():
    # Generate sample data for side1 graph
    fig = go.Figure()
    df = df = pd.read_csv("./final_to.csv")
    res = df['target'].value_counts().tolist()
    fig.add_trace(go.Pie(labels=['positive','nagetive'], values=res))

    fig.update_layout(title='classification des articles')

    return dcc.Graph(figure=fig)


def generate_side2_graph():
    df = pd.read_csv("./final_to.csv")
    urls = df['url']
    sites = [urlparse(url).netloc.replace('www.', '').replace('.com', '') for url in urls]
    site_counts = pd.Series(sites).value_counts()

    fig = go.Figure(data=go.Bar(x=site_counts.tolist(), y=site_counts.index.tolist(), orientation='h'))
    fig.update_layout(title='Sites de news', xaxis_title='Count', yaxis_title='Site')

    return dcc.Graph(figure=fig)


@app.callback(Output("page-content", "children"), [Input("url", "pathname")])
def render_page_content(pathname):
    if pathname == "/":
        return html.Div(
            [
                html.H2("Bienvenue"),
                html.Div(
                    className="row",
                    children=[
                        html.Div(className="col-9", style={"height": "88vh", 'width': '60vw'}, children=[generate_main_graph()]),
                        html.Div(className="col-3", style={"height": "88vh", 'width': '23vw'}, children=[
                            html.Div(className="row", style={"height": "44vh"}, children=[generate_side1_graph()]),
                            html.Div(className="row", style={"height": "44vh"}, children=[generate_side2_graph()])
                        ]),
                        # html.Div(className="col-9", style={"height": "88vh", 'width': '83vw'}, children=[generate_main_graph_1()]),
                    ]
                )
            ]
        )
    elif pathname == "/Data":
        return html.Div(
        [
            html.P(id="table_out"),
            dash_table.DataTable(
                id="table",
                columns=[{"name": i, "id": i} for i in df.columns],
                data=df.to_dict("records"),
                style_cell={
                    "textAlign": "center",
                    "whiteSpace": "normal",
                    "padding": "5px",
                    "backgroundColor": "#f2f2f2",
                    "color": "black",
                },
                style_header={
                    "backgroundColor": "#4CAF50",
                    "color": "white",
                    "fontWeight": "bold",
                    "padding": "5px",
                },
                style_data={
                    "backgroundColor": "#ffffff",
                    "color": "black",
                    "padding": "5px",
                },
            ),
        ]
    )
    elif pathname == "/Model":
        return html.Div(
            style={
                "display": "flex",
                "flex-direction": "column",
                "align-items": "center",
                "justify-content": "center",
                "height": "80vh",  # Adjust the height as needed
            },
            children=[
                html.H2("Sentiment Analysis"),
                dcc.Input(
                    id="text-input",
                    type="text",
                    placeholder="Enter text",
                    style={"margin-bottom": "1rem", "padding": "0.5rem", "width": "50%"},
                ),
                html.Button(
                    "Submit",
                    id="submit-button",
                    n_clicks=0,
                    style={"background-color": "#4CAF50", "color": "white", "padding": "0.5rem"},
                ),
                html.Div(
                    id="result-output",
                    style={
                        "margin-top": "2rem",
                        "padding": "1rem",
                        "border": "1px solid #ccc",
                        "border-radius": "5px",
                        "background-color": "#f2f2f2",
                        "text-align": "center",
                        "width": "80%",
                        "max-width": "400px",
                    },
                ),
            ]
        )
    # If the user tries to reach a different page, return a 404 message
    return html.Div(
        [
            html.H1("404: Not found", className="text-danger"),
            html.Hr(),
            html.P(f"The pathname {pathname} was not recognized..."),
        ],
        className="p-3 bg-light rounded-3",
    )


@app.callback(
    Output("result-output", "children"),
    [Input("submit-button", "n_clicks")],
    [State("text-input", "value")]
)
def display_sentiment_result(n_clicks, text_input):
    if n_clicks > 0:
        predicted_sentiment = predict_sentiment(text_input)
        # if (abs(predicted_sentiment[0] - 0.6) < 0.1 and abs(predicted_sentiment[1] - 0.4) < 0.1) or (abs(predicted_sentiment[1] - 0.6) < 0.1 and abs(predicted_sentiment[0] - 0.4) < 0.1):
        #     resultat = "Neutral"
        if predicted_sentiment[0] < predicted_sentiment[1]:
            resultat = "Positive"
        else:
            resultat = "Negative"
        return html.P(f"Predicted sentiment: {resultat}")
    else:
        return html.P("Enter text and click submit.")


# Load the saved model and tokenizer
import keras
import pickle
from tensorflow.keras.preprocessing.sequence import pad_sequences

model = keras.models.load_model('sentiment_analysis_model.h5')
with open('tokenizer.pickle', 'rb') as handle:
    tokenizer = pickle.load(handle)


def predict_sentiment(text):
    # Tokenize and pad the input text
    text_sequence = tokenizer.texts_to_sequences([text])
    text_sequence = pad_sequences(text_sequence, maxlen=100)

    return model.predict(text_sequence)[0]


if __name__ == "__main__":
    app.run_server(debug=True)
