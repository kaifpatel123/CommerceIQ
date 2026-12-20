# CommerceIQ
An end-to-end E-commerce Business Intelligence platform using Python, SQL, Machine Learning, Customer Segmentation, Market Basket Analysis, and Sales Forecasting.
# CommerceIQ — E-commerce Business Intelligence Platform

**Turning E-commerce Data into Business Intelligence.**

CommerceIQ is an end-to-end Data Science and Business Intelligence project designed to analyze e-commerce transactions, understand customer purchasing behaviour, discover product associations, and forecast future sales.

The platform combines **Data Analytics, Statistical Analysis, Machine Learning, and Business Intelligence** to transform raw transaction data into actionable business insights.

---

## Project Overview

E-commerce businesses generate large volumes of transactional data every day. However, raw transaction records alone cannot explain customer behaviour, product relationships, or future sales trends.

CommerceIQ aims to solve this problem by developing an integrated analytics platform that helps businesses:

- Understand sales performance and revenue trends.
- Identify valuable customer segments.
- Discover frequently purchased product combinations.
- Forecast future revenue and product demand.
- Support data-driven business decisions.

## Key Features

### 1. Sales Performance Analytics
- Revenue and order analysis.
- Product performance analysis.
- Country-wise sales distribution.
- Monthly and seasonal sales trends.
- Average Order Value (AOV).
- Key Performance Indicators (KPIs).

### 2. Customer Segmentation
- Recency, Frequency and Monetary (RFM) analysis.
- Customer behavioural analysis.
- K-means clustering.
- Identification of high-value customers.
- Customer segment profiling.

### 3. Market Basket Analysis
- Product association discovery.
- Apriori algorithm.
- Association rule mining.
- Support, Confidence and Lift analysis.
- Cross-selling recommendations.

### 4. Revenue and Demand Forecasting
- Historical sales trend analysis.
- Time-series decomposition.
- Seasonal pattern identification.
- Revenue forecasting.
- Product demand forecasting.
- Model performance comparison.

### 5. Business Intelligence Dashboard
- Interactive sales dashboards.
- Customer segmentation visualization.
- Product association insights.
- Revenue forecasting visualization.
- Business performance monitoring.

---

## Dataset

**Dataset:** Online Retail II

**Source:** UCI Machine Learning Repository

https://archive.ics.uci.edu/dataset/502/online+retail+ii

Dataset characteristics:

- Approximately 1.07 million transaction records.
- Transaction period: December 2009 – December 2011.
- Contains product, invoice, customer and geographical information.
- Includes transactions from a UK-based online retail business.

### Dataset Attributes

| Attribute | Description |
|---|---|
| Invoice | Invoice / transaction number |
| StockCode | Product identifier |
| Description | Product description |
| Quantity | Number of items purchased |
| InvoiceDate | Transaction date and time |
| Price | Unit price |
| Customer ID | Customer identifier |
| Country | Customer country |

**Note:** The dataset contains missing values, cancelled transactions and returns. These will be investigated and handled during data preprocessing.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Data Visualization | Matplotlib, Seaborn, Plotly |
| Database | PostgreSQL |
| Machine Learning | Scikit-learn |
| Clustering | K-means |
| Association Mining | Apriori, Mlxtend |
| Forecasting | Statsmodels, XGBoost |
| Business Intelligence | Power BI |
| Backend | FastAPI |
| Frontend | React |
| Version Control | Git, GitHub |

---

## Project Architecture

```text
Raw E-commerce Data
        |
        v
Data Acquisition
        |
        v
Data Cleaning & Preprocessing
        |
        v
PostgreSQL Database
        |
        v
Exploratory Data Analysis
        |
        v
Analytics & Machine Learning
        |
        +-------------------------+
        |            |            |
        v            v            v
   Customer      Market Basket   Revenue &
 Segmentation      Analysis      Forecasting
        |            |            |
        +------------+------------+
                     |
                     v
             Business Intelligence
                     |
              +------+------+
              |             |
              v             v
           Power BI    FastAPI + React
              |             |
              +------+------+
                     |
                     v
              Business Insights
```

---

## Repository Structure

```text
CommerceIQ/
│
├── data/
│   ├── raw/online_retail_II.xlsx
│   └── processed/
│       ├── online_retail_clean.csv
│       └── rfm_features.csv
│
├── notebooks/
│   ├── 02_data_preprocessing.ipynb
│   ├── 03_exploratory_data_analysis.ipynb
│   └── 06_customer_segmentation.ipynb
│
├── src/
│   ├── analytics/
│   │   ├── market_basket.py
│   │   └── rfm.py
│   ├── database/connection.py
│   └── data/
│       ├── load_to_postgres.py
│       └── validate_database.py
│
├── sql/
│   ├── schema.sql
│   ├── validation.sql
│   └── business_analytics.sql
│
├── docs/database_architecture.md
├── reports/
│   ├── business_insights.md
│   ├── database_validation.md
│   └── figures/
├── tests/
│   ├── test_load_to_postgres.py
│   ├── test_market_basket.py
│   └── test_rfm.py
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Phase 4: PostgreSQL Database and ETL

The Phase 4 schema, ETL, and validation have been run against the local PostgreSQL database. `sql/business_analytics.sql` includes the core business questions plus customer retention segmentation and product unit-volume queries.

The database contains normalized `customers`, `countries`, `products`, `invoices`, and `invoice_items` tables. The ETL preserves missing customer IDs, repeated transaction rows, row-level source timestamps, and source descriptions. See [docs/database_architecture.md](docs/database_architecture.md) for the ER diagram and data-preservation decisions.

After PostgreSQL is installed and running:

```powershell
Copy-Item .env.example .env
# Edit .env and set the local DB_PASSWORD.
createdb -U postgres commerceiq
psql -U postgres -d commerceiq -v ON_ERROR_STOP=1 -f sql/schema.sql
python -m src.data.load_to_postgres
python -m src.data.validate_database
psql -U postgres -d commerceiq -v ON_ERROR_STOP=1 -f sql/validation.sql
psql -U postgres -d commerceiq -v ON_ERROR_STOP=1 -f sql/business_analytics.sql
python -m unittest discover -s tests -v
```

`.env` is ignored by Git; do not commit database credentials. The validation script records observed values in `reports/database_validation.md` and does not report success until it has compared against PostgreSQL.

## Phase 6, Task 01: RFM Feature Engineering

Create one row per identified customer with Recency, Frequency, and Monetary features:

```powershell
python -m src.analytics.rfm
```

The command writes `data/processed/rfm_features.csv` using **December 10, 2011** as the default reference date. Override it with `--reference-date YYYY-MM-DD` when needed. `recency` is the number of days since the last purchase, `frequency` is the number of distinct invoices, and `monetary` is the sum of recorded transaction revenue. Rows without a customer ID are excluded.

The K-means notebook is [notebooks/06_customer_segmentation.ipynb](notebooks/06_customer_segmentation.ipynb). Its K=3 profiles are summarized in [reports/business_insights.md](reports/business_insights.md). K=3 is a provisional business choice; K=2 achieved the higher silhouette score.

## Phase 7, Task 01: Transaction-Product Extraction

Extract the PostgreSQL invoice-item rows for the market basket workflow:

```powershell
python -m src.analytics.market_basket
```

The command writes `data/processed/market_basket_transactions.csv`. It retains one row per source invoice-item row, the invoice number as `transaction_id`, the stock code, both canonical and source descriptions, quantity, revenue, source row number, and source timestamp. No product filters or basket-level deduplication are applied during extraction; those decisions belong to the basket-preparation step. Override the output with `--output path\to\file.csv`.

---

## Project Roadmap

- [x] Phase 1: Business Understanding and Project Architecture
- [ ] Phase 2: Data Acquisition and Preprocessing
- [ ] Phase 3: Exploratory Data Analysis
- [x] Phase 4: PostgreSQL Database Design and ETL
- [x] Phase 5: SQL Business Analytics
- [ ] Phase 6: Customer Segmentation using K-means (RFM engineering and exploratory K-means analysis complete; model selection remains provisional)
- [ ] Phase 7: Market Basket Analysis using Apriori
- [ ] Phase 8: Revenue and Demand Forecasting
- [ ] Phase 9: Power BI Dashboard Development
- [ ] Phase 10: FastAPI and React Integration
- [ ] Phase 11: Testing and Deployment
- [ ] Phase 12: Documentation and Final Evaluation

---

## Key Performance Metrics

The project will evaluate different analytical components using appropriate metrics.

| Component | Evaluation Metrics |
|---|---|
| Customer Segmentation | Silhouette Score, Davies-Bouldin Index |
| Market Basket Analysis | Support, Confidence, Lift |
| Revenue Forecasting | MAE, RMSE, MAPE |
| Business Analytics | Revenue, AOV, Orders, Customer Retention |

---

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/kaifpatel123/CommerceIQ.git

cd CommerceIQ
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Download the Dataset

Download Online Retail II from:

https://archive.ics.uci.edu/dataset/502/online+retail+ii

Place the downloaded Excel file inside:

```text
data/raw/
```

### 5. Start Exploring

Launch Jupyter Notebook:

```bash
jupyter notebook
```

Open:

```text
notebooks/01_data_understanding.ipynb
```

---

## Expected Outcomes

CommerceIQ aims to deliver:

- A structured and cleaned e-commerce transaction dataset.
- A relational PostgreSQL database.
- Comprehensive sales and customer analytics.
- Machine learning-based customer segmentation.
- Product association and cross-selling insights.
- Revenue and demand forecasting models.
- An interactive business intelligence dashboard.
- An end-to-end analytics application.

---

## Future Enhancements

- Automated data ingestion pipelines.
- Real-time analytics.
- Advanced customer lifetime value prediction.
- Customer churn prediction.
- Personalized product recommendations.
- Automated business insight generation.
- Cloud-based deployment.

---

## Author

**Kaif Patel**

Data Science & Computer Science Student

GitHub: https://github.com/kaifpatel123

---

## License

This project is intended for educational, research, and portfolio purposes.

---

**CommerceIQ — From Transactions to Intelligence.**
