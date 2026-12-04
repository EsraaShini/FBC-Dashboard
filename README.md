# Superstore Executive Dashboard

An interactive Business Intelligence dashboard built with **Streamlit** and **Plotly** to explore Superstore sales and profit performance, with an optional customer segmentation (RFM clustering) section.

## Live Demo

[Open the dashboard](https://fbc-dashboard.streamlit.app/)

## Features

- **Sidebar filters:** Region, Category, and Year (multi-select), with a live count of rows after filtering.
- **KPIs:** Total Sales, Total Profit, Total Orders, Total Quantity, and Profit Margin.
- **Interactive charts (Plotly):**
  - Sales by Month (line chart)
  - Profit by Sub-Category (horizontal bar chart)
  - Sales by Category (pie chart)
  - Sales by Region (bar chart)
  - Top 10 Countries by Sales (horizontal bar chart)
- **Data table:** Browse the filtered data and download it as a CSV file.
- **Customer Clusters:** Distribution of customers across clusters and the average Recency, Frequency, and Monetary (RFM) values per cluster. This section appears when `customers_clusters.csv` is available.

## Tech Stack

- Python
- Streamlit
- Pandas
- Plotly

## Project Structure

```
FBC-Dashboard/
├── app.py                    # Streamlit dashboard
├── requirements.txt          # Python dependencies
├── SuperStoreOrders.csv      # Superstore orders dataset
├── customers_clusters.csv    # Customer clusters (optional)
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
streamlit run app.py
```

## Data

The dashboard reads `SuperStoreOrders.csv`, which includes order details such as order date, region, country, category, sub-category, sales, profit, and quantity.

Data preparation done in the app:
- Converting `sales` to a numeric column (removing thousands separators).
- Parsing `order_date` as a date and deriving a `month` column for the time series.

## Auther 
Team FBC
