# Retail Sales ETL and Analytics Pipeline

An end-to-end data engineering pipeline designed to ingest, clean, model, and visualize retail sales transaction data.

---

## 🎯 Business Problem

A retail company receives daily transaction feeds from multiple outlets. These feeds contain dirty data—duplicate entries, missing keys, inconsistent date formats, negative product quantities, and orphaned records. 

The objective of this project is to:
1. **Extract**: Read raw, dirty CSV transaction files.
2. **Transform**: Clean the data, validate schemas, resolve date formatting inconsistencies, enforce referential integrity, and calculate calculated columns like `total_price`.
3. **Load**: Load the clean, structured data into a relational database (MySQL) using proper schema design (Primary and Foreign Keys).
4. **Analyze**: Run analytical SQL queries to answer critical business questions.
5. **Visualize**: Present business insights on an interactive Streamlit dashboard.

---

## 🛠️ Tech Stack

*   **Language**: Python 3.13
*   **Data Processing**: Pandas (Python Data Analysis Library)
*   **Database**: MySQL Server 8.0
*   **DB Driver & ORM**: SQLAlchemy & mysql-connector-python
*   **Dashboard**: Streamlit & Plotly
*   **Configuration**: dotenv (`.env` files)
*   **Logging**: Python `logging` module

---

## 📐 Pipeline Architecture

```text
  ┌──────────────┐
  │  CSV Files   │ (customers.csv, products.csv, orders.csv, order_items.csv)
  └──────┬───────┘
         │
         ▼  (Python / Pandas)
  ┌──────────────┐
  │   Extract    │ (Read dirty datasets)
  └──────┬───────┘
         │
         ▼  (Pandas Data Cleaning)
  ┌──────────────┐
  │  Transform   │ (Deduplication, NULL handling, FK validation, Total Price calc)
  └──────┬───────┘
         │
         ▼  (SQLAlchemy)
  ┌──────────────┐
  │     Load     │ (Truncate and load tables, create relational constraints)
  └──────┬───────┘
         │
         ├──► [ MySQL Database ] ──► [ SQL View (sales) ]
         │                                   │
         ▼                                   ▼
  ┌──────────────┐                   ┌──────────────┐
  │ SQL Analysis │ (queries.sql)     │ Streamlit DB │ (dashboard.py)
  └──────────────┘                   └──────────────┘
```

---

## 🗄️ Relational Database Schema Design

The target relational database consists of 4 tables and 1 analytical view.

```mermaid
erDiagram
    CUSTOMERS {
        varchar customer_id PK
        varchar customer_name
        varchar city
        varchar state
    }
    PRODUCTS {
        varchar product_id PK
        varchar product_name
        varchar category
        decimal price
    }
    ORDERS {
        varchar order_id PK
        varchar customer_id FK
        datetime order_date
    }
    ORDER_ITEMS {
        varchar order_item_id PK
        varchar order_id FK
        varchar product_id FK
        int quantity
        decimal total_price
    }

    CUSTOMERS ||--o{ ORDERS : "places"
    ORDERS ||--|{ ORDER_ITEMS : "contains"
    PRODUCTS ||--o{ ORDER_ITEMS : "ordered_in"
```

### Analytical View: `sales`
A SQL view named `sales` is created automatically on top of the normalized tables to present a flattened, unified dataset for simplified dashboarding and reporting:
```sql
CREATE OR REPLACE VIEW sales AS
SELECT 
    oi.order_item_id, oi.order_id, o.customer_id, c.customer_name,
    c.city, c.state, oi.product_id, p.product_name, p.category,
    p.price, oi.quantity, oi.total_price, o.order_date
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN customers c ON o.customer_id = c.customer_id
JOIN products p ON oi.product_id = p.product_id;
```

---

## 📁 Project Structure

```text
d:\ETL\
├── data/
│   ├── customers.csv         # Raw customer profiles
│   ├── products.csv          # Product catalogs
│   ├── orders.csv            # Order records
│   ├── order_items.csv       # Line-level order details
│   └── generate_data.py      # Dirty sample data generator
├── .env                      # Database configuration credentials
├── config.py                 # Central configurations & folder structures
├── logger.py                 # PIPELINE Logger
├── extract.py                # Extraction modules using pd.read_csv
├── transform.py              # Transformation & data cleaning rules
├── load.py                   # MySQL loading & view schema script
├── main.py                   # Main pipeline runner/orchestrator
├── queries.sql               # SQL solutions to business questions
├── dashboard.py              # Streamlit dashboard script
├── requirements.txt          # Python dependencies list
└── README.md                 # Project documentation (this file)
```

---

## ⚙️ Setup and Execution Guide

### 1. Prerequisite: MySQL Server
Ensure MySQL Server is running locally. Create a user (or use `root`) and verify the port is `3306`.

### 2. Configure Environment Variables
Create a file named `.env` in the root directory:
```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=YOUR_PASSWORD
DB_NAME=retail_sales_etl
```

### 3. Initialize Virtual Environment and Install Dependencies
Create a Python virtual environment and install packages:
```powershell
# Create venv
python -m venv .venv

# Activate venv
.venv\Scripts\Activate.ps1

# Install requirements
pip install -r requirements.txt
```

### 4. Run Data Generator (Optional)
Construct synthetic dirty data (creates `data/` folder and populated CSVs):
```bash
python data/generate_data.py
```

### 5. Execute ETL Pipeline
Run the pipeline to extract data, execute cleaning filters, write to MySQL, and create database views:
```bash
python main.py
```
Check `pipeline.log` to audit extraction shapes, dropped duplicates/nulls, and loading results.

### 6. Run SQL Analysis
To test the SQL queries, run the queries in `queries.sql` against your MySQL database using your preferred MySQL client (e.g. MySQL Workbench, DBeaver, or command line).

### 7. Launch Streamlit Dashboard
Open the interactive reporting dashboard:
```bash
streamlit run dashboard.py
```
A browser window will automatically open showing live metrics and charts.

---

## 📊 Business Insights (SQL queries inside queries.sql)

Here are the key metrics and questions answered by our SQL analysis:
*   **Top 10 Customers**: Highest-spending buyers mapped by revenue.
*   **Highest Selling Product**: Best-performing item by physical quantity sold.
*   **Monthly Revenue**: Chronological sales trends to measure company growth.
*   **Average Order Value (AOV)**: Standard customer spending per transaction.
*   **Revenue by Category**: Product category performance.
*   **Top City**: Geography generating the highest sales revenue.
