import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

# Ensure the data directory exists
data_dir = Path(__file__).resolve().parent
data_dir.mkdir(parents=True, exist_ok=True)

# Configurations for generation
NUM_CUSTOMERS = 200
NUM_PRODUCTS = 50
NUM_ORDERS = 800
NUM_ORDER_ITEMS = 1500

print("Generating dirty retail datasets...")

# -----------------
# 1. Customers Data
# -----------------
cities_states = [
    ("New York", "NY"), ("Los Angeles", "CA"), ("Chicago", "IL"), 
    ("Houston", "TX"), ("Phoenix", "AZ"), ("Philadelphia", "PA"), 
    ("San Antonio", "TX"), ("San Diego", "CA"), ("Dallas", "TX"), 
    ("San Jose", "CA"), ("Austin", "TX"), ("Jacksonville", "FL"),
    ("San Francisco", "CA"), ("Indianapolis", "IN"), ("Columbus", "OH"),
    ("Charlotte", "NC"), ("Seattle", "WA"), ("Denver", "CO")
]

first_names = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda", 
               "William", "Elizabeth", "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica"]
last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", 
              "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas"]

customers = []
customer_ids = []

# Valid Customers
for i in range(1, NUM_CUSTOMERS + 1):
    c_id = f"CUST{i:04d}"
    name = f"{random.choice(first_names)} {random.choice(last_names)}"
    city, state = random.choice(cities_states)
    customers.append([c_id, name, city, state])
    customer_ids.append(c_id)

# Inject Dirty Customer Data (Null names, null cities, duplicates, etc.)
# 5 Duplicate records
for _ in range(5):
    customers.append(random.choice(customers))

# 3 Records with null customer_id (critical)
customers.append(["", "Null ID Customer", "Chicago", "IL"])
# 3 Records with null name
customers.append([f"CUST{NUM_CUSTOMERS+1:04d}", "", "Houston", "TX"])
# 3 Records with null city/state
customers.append([f"CUST{NUM_CUSTOMERS+2:04d}", "John Doe", "", ""])
customer_ids.append(f"CUST{NUM_CUSTOMERS+2:04d}")

with open(data_dir / "customers.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["customer_id", "customer_name", "city", "state"])
    writer.writerows(customers)


# -----------------
# 2. Products Data
# -----------------
categories_products = {
    "Electronics": ["Smartphone", "Laptop", "Wireless Headphones", "Smartwatch", "Bluetooth Speaker", "Tablet", "LED TV"],
    "Apparel": ["T-Shirt", "Jeans", "Hoodie", "Sneakers", "Running Shoes", "Socks", "Jacket", "Cap"],
    "Home & Kitchen": ["Air Fryer", "Blender", "Coffee Maker", "Toaster", "Vacuum Cleaner", "Microwave", "Dinnerware Set"],
    "Books": ["Mystery Novel", "Sci-Fi Novel", "Biography", "Self-Help Book", "History Book", "Cookbook"],
    "Beauty": ["Moisturizer", "Sunscreen", "Shampoo", "Lipstick", "Perfume", "Face Wash"]
}

products = []
product_ids = []

# Valid Products
p_count = 1
for cat, prod_list in categories_products.items():
    for name in prod_list:
        p_id = f"PROD{p_count:04d}"
        price = round(random.uniform(5.99, 1200.00), 2)
        products.append([p_id, name, cat, price])
        product_ids.append(p_id)
        p_count += 1

# Inject Dirty Product Data
# 3 Duplicates
for _ in range(3):
    products.append(random.choice(products))

# Null Category
products.append([f"PROD{p_count:04d}", "Mystery Box", "", 19.99])
product_ids.append(f"PROD{p_count:04d}")
p_count += 1

# Null ID (critical)
products.append(["", "Broken Toy", "Toys", 4.99])

# Negative/Null Price
products.append([f"PROD{p_count:04d}", "Defective Cable", "Electronics", -10.00])
product_ids.append(f"PROD{p_count:04d}")
p_count += 1
products.append([f"PROD{p_count:04d}", "Sample Item", "Beauty", ""])
product_ids.append(f"PROD{p_count:04d}")
p_count += 1

with open(data_dir / "products.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["product_id", "product_name", "category", "price"])
    writer.writerows(products)


# -----------------
# 3. Orders Data
# -----------------
orders = []
order_ids = []
start_date = datetime(2025, 1, 1)

# Valid Orders
for i in range(1, NUM_ORDERS + 1):
    o_id = f"ORD{i:05d}"
    c_id = random.choice(customer_ids)
    
    # Generate dates with different formats to test transformation
    days_offset = random.randint(0, 500)
    o_date = start_date + timedelta(days=days_offset, hours=random.randint(0, 23), minutes=random.randint(0, 59))
    
    fmt_choice = random.choice(["%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%m/%d/%Y %I:%M %p", "%d-%m-%Y"])
    o_date_str = o_date.strftime(fmt_choice)
    
    orders.append([o_id, c_id, o_date_str])
    order_ids.append(o_id)

# Inject Dirty Orders Data
# Duplicates
for _ in range(10):
    orders.append(random.choice(orders))

# Invalid Customer ID (Foreign Key violation)
orders.append([f"ORD{NUM_ORDERS+1:05d}", "CUST9999", "2026-03-15 10:30:00"]) # CUST9999 does not exist
order_ids.append(f"ORD{NUM_ORDERS+1:05d}")

# Null customer_id
orders.append([f"ORD{NUM_ORDERS+2:05d}", "", "2026-03-16 11:00:00"])
order_ids.append(f"ORD{NUM_ORDERS+2:05d}")

# Invalid dates
orders.append([f"ORD{NUM_ORDERS+3:05d}", random.choice(customer_ids), "NOT_A_DATE"])
order_ids.append(f"ORD{NUM_ORDERS+3:05d}")
orders.append([f"ORD{NUM_ORDERS+4:05d}", random.choice(customer_ids), ""])
order_ids.append(f"ORD{NUM_ORDERS+4:05d}")

with open(data_dir / "orders.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["order_id", "customer_id", "order_date"])
    writer.writerows(orders)


# -----------------
# 4. Order Items Data
# -----------------
order_items = []

# Valid Order Items
for i in range(1, NUM_ORDER_ITEMS + 1):
    oi_id = f"ITEM{i:06d}"
    o_id = random.choice(order_ids)
    p_id = random.choice(product_ids)
    qty = random.randint(1, 5)
    order_items.append([oi_id, o_id, p_id, qty])

# Inject Dirty Order Items
# Duplicates
for _ in range(15):
    order_items.append(random.choice(order_items))

# Invalid order_id (FK violation)
order_items.append([f"ITEM{NUM_ORDER_ITEMS+1:06d}", "ORD99999", random.choice(product_ids), 2])
# Invalid product_id (FK violation)
order_items.append([f"ITEM{NUM_ORDER_ITEMS+2:06d}", random.choice(order_ids), "PROD9999", 1])

# Negative/Zero quantity
order_items.append([f"ITEM{NUM_ORDER_ITEMS+3:06d}", random.choice(order_ids), random.choice(product_ids), 0])
order_items.append([f"ITEM{NUM_ORDER_ITEMS+4:06d}", random.choice(order_ids), random.choice(product_ids), -3])

# Null quantity
order_items.append([f"ITEM{NUM_ORDER_ITEMS+5:06d}", random.choice(order_ids), random.choice(product_ids), ""])

# Null ID (critical)
order_items.append(["", random.choice(order_ids), random.choice(product_ids), 1])

with open(data_dir / "order_items.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["order_item_id", "order_id", "product_id", "quantity"])
    writer.writerows(order_items)

print(f"Data generation complete! Saved in {data_dir}")
print(f"Generated: {len(customers)} customers, {len(products)} products, {len(orders)} orders, {len(order_items)} order items (including dirty records).")
