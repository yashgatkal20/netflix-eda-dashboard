"""
Netflix Interactive Dashboard
==============================
Plotly Dash app for exploring Netflix content trends.
Run: python dashboard.py  →  open http://127.0.0.1:8050
"""

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output

# ── Load & prepare data ────────────────────────────────────────────────────────
df = pd.read_csv("data/netflix_titles.csv")
df["director"].fillna("Unknown", inplace=True)
df["country"].fillna("Unknown", inplace=True)
df["rating"].fillna("Not Rated", inplace=True)
df.dropna(subset=["date_added"], inplace=True)
df["date_added"] = pd.to_datetime(df["date_added"].str.strip(), errors="coerce")
df["year_added"] = df["date_added"].dt.year
df["month_added"] = df["date_added"].dt.month_name()

countries = sorted(
    df["country"].str.split(", ").explode().str.strip()
    .replace("Unknown", np.nan).dropna().unique()
)
ratings = sorted(df["rating"].unique())

# ── App Layout ─────────────────────────────────────────────────────────────────
app = Dash(__name__)
app.title = "Netflix Analytics Dashboard"

app.layout = html.Div(
    style={"backgroundColor": "#141414", "color": "#FFFFFF", "fontFamily": "Arial, sans-serif", "padding": "20px"},
    children=[
        # Header
        html.Div([
            html.H1("🎬 Netflix Content Analytics", style={"color": "#E50914", "textAlign": "center"}),
            html.P("Explore trends across Netflix's global content library.",
                   style={"textAlign": "center", "color": "#aaa"}),
        ]),

        # Filters
        html.Div([
            html.Div([
                html.Label("Content Type", style={"fontWeight": "bold"}),
                dcc.Dropdown(
                    id="type-filter",
                    options=[{"label": "All", "value": "All"}, {"label": "Movie", "value": "Movie"},
                             {"label": "TV Show", "value": "TV Show"}],
                    value="All",
                    clearable=False,
                    style={"color": "#000"}
                ),
            ], style={"width": "30%", "display": "inline-block", "marginRight": "5%"}),

            html.Div([
                html.Label("Rating", style={"fontWeight": "bold"}),
                dcc.Dropdown(
                    id="rating-filter",
                    options=[{"label": "All", "value": "All"}] + [{"label": r, "value": r} for r in ratings],
                    value="All",
                    clearable=False,
                    style={"color": "#000"}
                ),
            ], style={"width": "30%", "display": "inline-block"}),
        ], style={"marginBottom": "30px"}),

        # KPI Cards
        html.Div(id="kpi-cards", style={"display": "flex", "gap": "20px", "marginBottom": "30px"}),

        # Charts Row 1
        html.Div([
            html.Div(dcc.Graph(id="type-pie"), style={"width": "40%", "display": "inline-block"}),
            html.Div(dcc.Graph(id="yearly-line"), style={"width": "58%", "display": "inline-block", "float": "right"}),
        ], style={"marginBottom": "20px"}),

        # Charts Row 2
        html.Div([
            html.Div(dcc.Graph(id="top-countries"), style={"width": "48%", "display": "inline-block"}),
            html.Div(dcc.Graph(id="top-genres"), style={"width": "48%", "display": "inline-block", "float": "right"}),
        ]),
    ]
)


# ── Callbacks ──────────────────────────────────────────────────────────────────
def filter_df(type_val, rating_val):
    filtered = df.copy()
    if type_val != "All":
        filtered = filtered[filtered["type"] == type_val]
    if rating_val != "All":
        filtered = filtered[filtered["rating"] == rating_val]
    return filtered


@app.callback(Output("kpi-cards", "children"),
              [Input("type-filter", "value"), Input("rating-filter", "value")])
def update_kpis(type_val, rating_val):
    d = filter_df(type_val, rating_val)
    total = len(d)
    movies = len(d[d["type"] == "Movie"])
    shows = len(d[d["type"] == "TV Show"])
    countries_count = d["country"].str.split(", ").explode().str.strip().nunique()

    def card(label, value, color):
        return html.Div([
            html.H2(str(value), style={"color": color, "margin": "0", "fontSize": "2rem"}),
            html.P(label, style={"color": "#aaa", "margin": "5px 0 0 0"}),
        ], style={"backgroundColor": "#1f1f1f", "padding": "20px 30px",
                  "borderRadius": "10px", "flex": "1", "textAlign": "center",
                  "borderTop": f"4px solid {color}"})

    return [
        card("Total Titles", f"{total:,}", "#E50914"),
        card("Movies", f"{movies:,}", "#1f77b4"),
        card("TV Shows", f"{shows:,}", "#ff7f0e"),
        card("Countries", countries_count, "#2ca02c"),
    ]


@app.callback(Output("type-pie", "figure"),
              [Input("type-filter", "value"), Input("rating-filter", "value")])
def update_pie(type_val, rating_val):
    d = filter_df(type_val, rating_val)
    fig = px.pie(d, names="type", title="Content Type Split",
                 color_discrete_sequence=["#E50914", "#1f77b4"])
    fig.update_layout(paper_bgcolor="#1f1f1f", font_color="#fff", title_font_size=16)
    return fig


@app.callback(Output("yearly-line", "figure"),
              [Input("type-filter", "value"), Input("rating-filter", "value")])
def update_yearly(type_val, rating_val):
    d = filter_df(type_val, rating_val)
    yearly = d.groupby(["year_added", "type"]).size().reset_index(name="count").dropna()
    yearly["year_added"] = yearly["year_added"].astype(int)
    fig = px.line(yearly, x="year_added", y="count", color="type",
                  title="Content Added Per Year", markers=True,
                  color_discrete_sequence=["#E50914", "#1f77b4"])
    fig.update_layout(paper_bgcolor="#1f1f1f", plot_bgcolor="#1f1f1f",
                      font_color="#fff", title_font_size=16)
    return fig


@app.callback(Output("top-countries", "figure"),
              [Input("type-filter", "value"), Input("rating-filter", "value")])
def update_countries(type_val, rating_val):
    d = filter_df(type_val, rating_val)
    top = (d["country"].str.split(", ").explode().str.strip()
           .replace("Unknown", np.nan).dropna().value_counts().head(10).reset_index())
    top.columns = ["country", "count"]
    fig = px.bar(top, x="count", y="country", orientation="h",
                 title="Top 10 Countries by Content",
                 color="count", color_continuous_scale="Reds")
    fig.update_layout(paper_bgcolor="#1f1f1f", plot_bgcolor="#1f1f1f",
                      font_color="#fff", title_font_size=16, yaxis={"autorange": "reversed"})
    return fig


@app.callback(Output("top-genres", "figure"),
              [Input("type-filter", "value"), Input("rating-filter", "value")])
def update_genres(type_val, rating_val):
    d = filter_df(type_val, rating_val)
    top = (d["listed_in"].str.split(", ").explode().str.strip()
           .value_counts().head(12).reset_index())
    top.columns = ["genre", "count"]
    fig = px.bar(top, x="count", y="genre", orientation="h",
                 title="Top 12 Genres",
                 color="count", color_continuous_scale="Blues")
    fig.update_layout(paper_bgcolor="#1f1f1f", plot_bgcolor="#1f1f1f",
                      font_color="#fff", title_font_size=16, yaxis={"autorange": "reversed"})
    return fig


if __name__ == "__main__":
    app.run(debug=True)
