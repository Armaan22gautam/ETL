import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine
from config import DATABASE_URL, DB_NAME
import sys

# Set Page Config
st.set_page_config(
    page_title="Retail Sales ETL & Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium Look
st.markdown("""
<style>
    .main {
        background-color: #0f111a;
        color: #e6e6e6;
    }
    .stApp {
        background-color: #0f111a;
    }
    div[data-testid="stMetricValue"] {
        font-size: 28px;
        font-weight: 700;
        color: #00ffcc !important;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 14px;
        color: #8a9ba8 !important;
    }
    .metric-card {
        background-color: #1a1e30;
        padding: 20px;
        border-radius: 10px;
        border: 1px solid #2e344e;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
</style>
""", unsafe_allow_html=True)

# Database Connection
@st.cache_resource
def get_db_engine():
    try:
        engine = create_engine(DATABASE_URL)
        return engine
    except Exception as e:
        st.error(f"Failed to connect to the database: {e}")
        return None

@st.cache_data
def fetch_sales_data():
    engine = get_db_engine()
    if engine is None:
        return pd.DataFrame()
    
    query = "SELECT * FROM sales"
    try:
        with engine.connect() as conn:
            df = pd.read_sql_query(query, conn)
            # Ensure order_date is datetime
            df["order_date"] = pd.to_datetime(df["order_date"])
            return df
    except Exception as e:
        st.error(f"Error executing query: {e}")
        return pd.DataFrame()

# Main Title & Dashboard Setup
st.title("📊 Retail Sales ETL & Analytics Pipeline")
st.markdown("---")

# Fetch Data
with st.spinner("Fetching data from MySQL database..."):
    df = fetch_sales_data()

if df.empty:
    st.warning("No data found in the 'sales' view. Please ensure the ETL pipeline has run successfully (`python main.py`).")
    st.info("Check `pipeline.log` for details.")
    sys.exit()

# Sidebar Filters
st.sidebar.header("Filter Options")
st.sidebar.markdown("Use these filters to slice the sales data.")

# Date Range Filter
min_date = df["order_date"].min().date()
max_date = df["order_date"].max().date()
start_date, end_date = st.sidebar.date_input(
    "Select Date Range",
    value=[min_date, max_date],
    min_value=min_date,
    max_value=max_date
)

# Category Filter
all_categories = sorted(df["category"].unique())
selected_categories = st.sidebar.multiselect(
    "Select Categories",
    options=all_categories,
    default=all_categories
)

# State Filter
all_states = sorted(df["state"].unique())
selected_states = st.sidebar.multiselect(
    "Select States",
    options=all_states,
    default=all_states
)

# Filter Dataframe based on selection
filtered_df = df[
    (df["order_date"].dt.date >= start_date) & 
    (df["order_date"].dt.date <= end_date) &
    (df["category"].isin(selected_categories)) &
    (df["state"].isin(selected_states))
]

if filtered_df.empty:
    st.warning("No data matches the selected filters. Please expand your filtering options.")
else:
    # -----------------------------
    # KPI Section (Top Metrics)
    # -----------------------------
    total_revenue = filtered_df["total_price"].sum()
    total_orders = filtered_df["order_id"].nunique()
    avg_order_val = total_revenue / total_orders if total_orders > 0 else 0
    total_qty = filtered_df["quantity"].sum()
    unique_custs = filtered_df["customer_id"].nunique()
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(label="💰 Total Revenue", value=f"${total_revenue:,.2f}")
    with col2:
        st.metric(label="📦 Total Orders", value=f"{total_orders:,}")
    with col3:
        st.metric(label="💳 Average Order Value", value=f"${avg_order_val:,.2f}")
    with col4:
        st.metric(label="🛍️ Total Items Sold", value=f"{total_qty:,}")
    with col5:
        st.metric(label="👥 Unique Customers", value=f"{unique_custs:,}")
        
    st.markdown("---")

    # -----------------------------
    # Layout Grid for 5 Visuals
    # -----------------------------
    row1_col1, row1_col2 = st.columns(2)
    row2_col1, row2_col2 = st.columns(2)
    row3_col1, row3_col2 = st.columns([2, 1])

    # Plotly Theme Setup (Dark background, custom colors)
    plotly_template = "plotly_dark"
    color_discrete_sequence = px.colors.qualitative.Plotly

    # --- Visual 1: Monthly Revenue (Line / Area Chart) ---
    with row1_col1:
        st.subheader("📈 Monthly Revenue Trend")
        monthly_sales = filtered_df.groupby(filtered_df["order_date"].dt.to_period("M"))["total_price"].sum().reset_index()
        monthly_sales["order_date"] = monthly_sales["order_date"].astype(str)
        monthly_sales.columns = ["Month", "Revenue"]
        
        fig_revenue = px.area(
            monthly_sales, 
            x="Month", 
            y="Revenue",
            labels={"Revenue": "Revenue ($)"},
            template=plotly_template,
            color_discrete_sequence=["#00ffcc"]
        )
        fig_revenue.update_layout(
            margin=dict(l=40, r=40, t=10, b=40),
            hovermode="x unified",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_revenue, use_container_width=True)

    # --- Visual 2: Top Products (Bar Chart) ---
    with row1_col2:
        st.subheader("🏆 Top 10 Products by Revenue")
        top_products = filtered_df.groupby("product_name")["total_price"].sum().reset_index()
        top_products = top_products.sort_values(by="total_price", ascending=False).head(10)
        top_products.columns = ["Product Name", "Total Revenue ($)"]
        
        fig_products = px.bar(
            top_products,
            x="Total Revenue ($)",
            y="Product Name",
            orientation="h",
            template=plotly_template,
            color="Total Revenue ($)",
            color_continuous_scale="Viridis"
        )
        fig_products.update_layout(
            margin=dict(l=40, r=40, t=10, b=40),
            yaxis={'categoryorder':'total ascending'},
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_products, use_container_width=True)

    # --- Visual 3: Sales by Category (Donut Chart) ---
    with row2_col1:
        st.subheader("🍰 Sales Share by Category")
        category_sales = filtered_df.groupby("category")["total_price"].sum().reset_index()
        category_sales.columns = ["Category", "Revenue"]
        
        fig_category = px.pie(
            category_sales,
            values="Revenue",
            names="Category",
            hole=0.5,
            template=plotly_template,
            color_discrete_sequence=px.colors.sequential.Tealgrn
        )
        fig_category.update_layout(
            margin=dict(l=40, r=40, t=10, b=40),
            paper_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_category, use_container_width=True)

    # --- Visual 4: Top Customers (Horizontal Bar Chart) ---
    with row2_col2:
        st.subheader("👥 Top 10 Customers by Revenue")
        top_customers = filtered_df.groupby(["customer_id", "customer_name"])["total_price"].sum().reset_index()
        top_customers = top_customers.sort_values(by="total_price", ascending=False).head(10)
        # Create a display label combining name and ID
        top_customers["Customer Label"] = top_customers["customer_name"] + " (" + top_customers["customer_id"] + ")"
        top_customers.columns = ["CustomerID", "CustomerName", "Revenue", "Customer Label"]
        
        fig_customers = px.bar(
            top_customers,
            x="Revenue",
            y="Customer Label",
            orientation="h",
            labels={"Revenue": "Spent ($)", "Customer Label": "Customer"},
            template=plotly_template,
            color_discrete_sequence=["#ff9900"]
        )
        fig_customers.update_layout(
            margin=dict(l=40, r=40, t=10, b=40),
            yaxis={'categoryorder':'total ascending'},
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_customers, use_container_width=True)

    # --- Visual 5: Sales by Location (Geographic State Revenue) ---
    with row3_col1:
        st.subheader("🗺️ Sales Revenue by State")
        state_sales = filtered_df.groupby("state")["total_price"].sum().reset_index()
        state_sales.columns = ["State Code", "Revenue ($)"]
        
        # USA Map Plot (Choropleth) for U.S. State Codes
        fig_map = px.choropleth(
            state_sales,
            locations="State Code",
            locationmode="USA-states",
            color="Revenue ($)",
            scope="usa",
            template=plotly_template,
            color_continuous_scale="Purples"
        )
        fig_map.update_layout(
            geo=dict(bgcolor='rgba(0,0,0,0)', lakecolor='rgba(0,0,0,0)'),
            margin=dict(l=0, r=0, t=10, b=0),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_map, use_container_width=True)
        
    # --- Side visual/metric detail ---
    with row3_col2:
        st.subheader("🏙️ Top City by Sales")
        city_sales = filtered_df.groupby(["city", "state"])["total_price"].sum().reset_index()
        city_sales = city_sales.sort_values(by="total_price", ascending=False).head(5)
        city_sales.columns = ["City", "State", "Revenue ($)"]
        st.dataframe(city_sales, hide_index=True, use_container_width=True)

    # --- Data Explorer Section ---
    st.markdown("---")
    st.subheader("🔍 Sales Data Explorer")
    with st.expander("Click to view raw sales data table"):
        st.dataframe(
            filtered_df[["order_id", "order_date", "customer_name", "city", "state", "product_name", "category", "quantity", "price", "total_price"]].sort_values(by="order_date", ascending=False),
            use_container_width=True,
            hide_index=True
        )
