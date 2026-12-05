# Superstore Executive Dashboard

An interactive Business Intelligence dashboard built with **Streamlit** and **Plotly** to explore Superstore sales and profit performance, with an optional customer segmentation (RFM clustering) section.

## Live Demo

[Open the dashboard](https://fbc-dashboard.streamlit.app/)

## Features

- **Sidebar filters:** 
  - Region, Category (multi-select)
  - Year (multi-select) and a Date range limited to the selected years, so any month range can be chosen 
  - Live count of rows after filtering.

- **KPIs:** 
  - Total Sales, Total Profit, Total Orders, Total Quantity, and Profit Margin.
  - Large numbers are shortened (e.g. $4.30M, 60.6K)
  - Each KPI shows an up/down arrow with the percentage change compared with the previous period of the same length (Profit Margin is compared in percentage points)

- **Interactive charts (Plotly):**
  - Sales by Month (line chart)
  - Profit by Sub-Category (horizontal bar chart)
  - Sales by Category (pie chart)
  - Sales by Region (bar chart)
  - Top 10 Countries by Sales (horizontal bar chart)
  - Drill down into a category: choose a category and see profit by sub-category with a diverging color scale
- **Data table:** 
  Browse the filtered data and download it as a CSV file.
- **Customer Clusters:** 
  - Distribution of customers across clusters and the average Recency, Frequency, and Monetary (RFM) values per cluster. This section appears when `customers_clusters.csv` is available.
  - Pie chart of customers per cluster and a table with the average RFM values of each cluster

## Tech Stack

  - Python
  - Streamlit
  - Pandas
  - Plotly
  - scikit-learn (for the clustering analysis)

## Project Structure

```
FBC-Dashboard/
├── .streamlit/
│   └── config.toml           # Dashboard theme
├── app.py                    # Streamlit dashboard
├── requirements.txt          # Python dependencies
├── SuperStoreOrders.csv      # Superstore orders dataset
├── customers_clustered.csv   # Customer clusters (RFM results)
└── README.md
```

## How to Run Locally

1. Clone the repository:

```bash
git clone https://github.com/EsraaShini/FBC-Dashboard.git
cd FBC-Dashboard
```

2. (Optional) Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

3. Install the dependencies:

```bash
pip install -r requirements.txt
```

4. Run the app:

```bash
python -m streamlit run app.py
```

## Data

The dashboard reads `SuperStoreOrders.csv`, which includes order details such as order date, region, country, category, sub-category, sales, profit, and quantity and the clustering output file for the customer segments section.

Data preparation done in the app:
- Converting `sales` to a numeric column (removing thousands separators).
- Parsing `order_date` as a date and deriving a `month` column for the time series.

## Auther 
Team FBC
