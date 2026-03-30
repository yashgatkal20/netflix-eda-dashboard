# 🎬 Netflix EDA & Dashboard

An end-to-end Exploratory Data Analysis and interactive dashboard built on the Netflix Movies & TV Shows dataset.

## 📊 Project Overview

This project dives deep into Netflix's content library to uncover trends in genres, release years, countries, ratings, and more — visualized through an interactive Plotly dashboard.

## 🛠️ Tech Stack

- **Python** — Pandas, NumPy
- **Visualization** — Matplotlib, Seaborn, Plotly
- **Dashboard** — Plotly Dash

## 📁 Project Structure

```
netflix-eda-dashboard/
│
├── data/
│   └── netflix_titles.csv        # Dataset (download instructions below)
├── eda_analysis.py               # Full EDA with insights
├── dashboard.py                  # Interactive Plotly Dash app
├── requirements.txt
└── README.md
```

## 📦 Dataset

Download the dataset from Kaggle:  
👉 [Netflix Movies and TV Shows](https://www.kaggle.com/datasets/shivamb/netflix-shows)

Place `netflix_titles.csv` inside the `data/` folder.

## 🚀 Getting Started

```bash
# Clone the repo
git clone https://github.com/yashgatkal20/netflix-eda-dashboard.git
cd netflix-eda-dashboard

# Install dependencies
pip install -r requirements.txt

# Run EDA
python eda_analysis.py

# Launch Dashboard
python dashboard.py
```

Then open your browser at `http://127.0.0.1:8050`

## 🔍 Key Insights Explored

- Content type distribution (Movies vs TV Shows)
- Top 10 countries producing Netflix content
- Genre trends over the years
- Rating distribution across content types
- Director and cast frequency analysis
- Monthly/yearly content additions

## 📸 Dashboard Features

- Dropdown filters by content type, country, and rating
- Bar charts, pie charts, and time-series line graphs
- Heatmap of content additions by month and year
