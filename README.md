# E-Commerce Sales & Business Performance Analytics

An end-to-end data analytics project using the Brazilian E-Commerce Public Dataset by Olist. This project analyzes e-commerce sales, revenue trends, product categories, seller performance, customer distribution, and business KPIs using Python, SQL, spreadsheets, and Tableau Public.

## Project Overview

The objective of this project is to transform raw e-commerce data into meaningful business insights through data cleaning, exploratory data analysis, SQL querying, KPI calculation, and interactive dashboard development.

## Tools & Technologies

- **Python:** Pandas, NumPy, Matplotlib, Seaborn
- **Jupyter Notebook:** Exploratory Data Analysis
- **SQL / MySQL:** Data storage, querying, and business analysis
- **LibreOffice Calc:** KPI summaries and spreadsheet analysis
- **Tableau Public:** Interactive dashboards and data visualization
- **Git & GitHub:** Version control

## Project Workflow

1. Data collection and understanding
2. Data cleaning and preprocessing using Python
3. Exploratory Data Analysis (EDA)
4. Database creation and SQL business analysis
5. KPI calculation and spreadsheet analysis
6. Data visualization using Python
7. Interactive dashboard development using Tableau Public
8. Business insights and recommendations

## Repository Structure

```text
ecommerce-sales-business-analytics/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── notebooks/
│   └── olist_business_analysis.ipynb
│
├── src/
│   ├── clean.py
│   ├── eda.py
│   ├── export_tableau.py
│   └── load_mysql.py
│
├── sql/
│   ├── 01_schema.sql
│   └── 02_business_queries.sql
│
├── outputs/
│   ├── charts/
│   ├── csv_files/
│   └── dashboard.png
│
├── README.md
├── DATASET_SETUP.md
├── requirements.txt
└── .gitignore
```

## Key Performance Indicators

| KPI | Result |
|---|---:|
| Delivered Revenue (Item + Freight) | R$ 15,419,773.75 |
| Delivered Orders | 96,478 |
| Average Order Value | R$ 159.83 |
| Delivered Customers | 93,358 |
| Cancellation Rate | 0.63% |
| On-time Delivery Rate | 91.89% |
| Repeat Purchase Rate | 3.00% |

## Data Analysis & Visualizations

The project explores the following business areas:

- Monthly Revenue Trend
- Revenue by Product Category
- Top 10 Sellers by Revenue
- Orders by Customer State
- Review Distribution
- Customer and delivery performance

### Python Visualization Outputs

The generated charts are available in `outputs/charts/`.

## Interactive Tableau Dashboard

**View the Live Dashboard:** [Open E-Commerce Executive Overview on Tableau Public] https://public.tableau.com:9443/views/E-CommerceBusinessIntelligenceRevenueAnalytics/OrdersbyState?:language=en-US&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link

### Dashboard Preview

![E-Commerce Executive Overview](outputs/dashboard.png)

The dashboard presents key business metrics and visualizations, including revenue trends, category performance, top sellers, and orders by state.

## SQL Analysis

SQL queries are used to explore business performance, calculate metrics, and answer analytical questions.

The SQL scripts are available in the `sql/` folder:

- `01_schema.sql` – Database schema creation
- `02_business_queries.sql` – Business analysis queries

## How to Run the Project

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/ecommerce-sales-business-analytics.git
cd ecommerce-sales-business-analytics
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Prepare the dataset

Download the Olist dataset and place the original CSV files inside `data/raw/`.

Refer to `DATASET_SETUP.md` for dataset setup instructions.

### 5. Clean the data

Run from the project root:

```bash
python src/clean.py
```

### 6. Run exploratory data analysis

```bash
python src/eda.py
```

### 7. Generate Tableau exports

```bash
python src/export_tableau.py
```

### 8. Run the Jupyter Notebook

Launch Jupyter Notebook from the project root and open:

`notebooks/olist_business_analysis.ipynb`

### 9. Run SQL analysis

Import the schema and execute the queries from the `sql/` folder using MySQL.

## Key Business Focus Areas

- Revenue and order performance
- Product category contribution
- Seller revenue performance
- Geographic distribution of customers and orders
- Delivery and cancellation performance
- Customer purchasing behavior

## Dataset

**Brazilian E-Commerce Public Dataset by Olist**

The dataset contains anonymized information about orders, customers, sellers, products, payments, reviews, and delivery.

Dataset source: [Olist Brazilian E-Commerce Dataset – Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)


