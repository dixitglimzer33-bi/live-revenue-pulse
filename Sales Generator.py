import pandas as pd
import random
import time
import os
from datetime import datetime

# Product catalog with price ranges
product_catalog = {
    "Laptop": (40000, 90000),
    "Smartphone": (10000, 60000),
    "Headphones": (1000, 8000),
    "Shoes": (1500, 7000),
    "Backpack": (800, 4000)
}

cities = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Hyderabad"]
customer_types = ["New", "Returning"]
payment_modes = ["UPI", "Credit Card", "Debit Card", "Cash"]

file_name = "sales_data.csv"
max_rows = 150

# Create file if not exists
if not os.path.exists(file_name):
    df_init = pd.DataFrame(columns=[
        "OrderID", "Date", "City", "Product",
        "Category", "Quantity", "UnitPrice",
        "TotalPrice", "CustomerType", "PaymentMode"
    ])
    df_init.to_csv(file_name, index=False)

order_id = 1

while True:
    product = random.choice(list(product_catalog.keys()))
    price_range = product_catalog[product]
    
    quantity = random.randint(1, 3)
    unit_price = random.randint(*price_range)
    total_price = quantity * unit_price

    new_sale = {
        "OrderID": order_id,
        "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "City": random.choice(cities),
        "Product": product,
        "Category": "Electronics" if product in ["Laptop", "Smartphone", "Headphones"] else "Fashion",
        "Quantity": quantity,
        "UnitPrice": unit_price,
        "TotalPrice": total_price,
        "CustomerType": random.choice(customer_types),
        "PaymentMode": random.choice(payment_modes)
    }

    # Append data
    pd.DataFrame([new_sale]).to_csv(file_name, mode='a', header=False, index=False)

    print("New Sale:", new_sale)

    # Trim data occasionally
    if order_id % 10 == 0:
        df = pd.read_csv(file_name)
        if len(df) > max_rows:
            df.tail(max_rows).to_csv(file_name, index=False)

    order_id += 1

    time.sleep(30)