from sqlalchemy import create_engine, text
from config import DATABASE_URL
import re

def run_analytical_queries():
    engine = create_engine(DATABASE_URL)
    
    with open("queries.sql", "r", encoding="utf-8") as f:
        sql_content = f.read()
    
    # Split queries by semicolon, removing comments and whitespace
    # We use a simple regex to split, keeping in mind that we need to clean up comments
    queries = []
    current_query = []
    
    # Split by semicolon
    raw_statements = sql_content.split(";")
    for stmt in raw_statements:
        clean_stmt = []
        for line in stmt.split("\n"):
            # Strip comments
            stripped = line.strip()
            if stripped.startswith("--") or not stripped:
                continue
            clean_stmt.append(line)
        query_str = "\n".join(clean_stmt).strip()
        if query_str:
            queries.append(query_str)
            
    print("--- Running SQL Analytics ---")
    query_names = [
        "1. Top 10 Customers by Revenue",
        "2. Highest Selling Product (by Total Quantity Sold)",
        "3. Monthly Revenue",
        "4. Average Order Value (AOV)",
        "5. Revenue by Category",
        "6. Top City by Sales",
        "7. Revenue by Month of the Year (Seasonality Analysis)"
    ]
    
    with engine.connect() as conn:
        for idx, query in enumerate(queries):
            name = query_names[idx] if idx < len(query_names) else f"Query {idx+1}"
            print(f"\n* {name}")
            print("-" * 50)
            try:
                result = conn.execute(text(query))
                keys = result.keys()
                rows = result.fetchall()
                
                # Format output as a text table
                header = " | ".join(keys)
                print(header)
                print("-" * len(header))
                for row in rows:
                    # format each value
                    vals = []
                    for v in row:
                        if isinstance(v, float) or hasattr(v, 'quantize'):
                            vals.append(f"{float(v):.2f}")
                        else:
                            vals.append(str(v))
                    print(" | ".join(vals))
            except Exception as e:
                print(f"Error running query: {e}")
                
    engine.dispose()

if __name__ == "__main__":
    run_analytical_queries()
