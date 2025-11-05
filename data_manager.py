import streamlit as st
import pandas as pd
import os
import time

# --- File Paths ---
FARMERS_CSV = "farmers.csv"
BUYERS_CSV = "buyers.csv"
PRODUCTS_CSV = "products.csv"
ORDERS_CSV = "orders.csv"
CHATS_CSV = "chats.csv"

# --- Helper function to initialize CSV files ---
def initialize_csv(filepath, columns):
    """Creates a CSV file with given columns if it doesn't exist."""
    if not os.path.exists(filepath):
        pd.DataFrame(columns=columns).to_csv(filepath, index=False)

# --- Farmer Functions ---
@st.cache_data
def get_farmers_data():
    initialize_csv(FARMERS_CSV, ["id", "name", "location", "contact"])
    return pd.read_csv(FARMERS_CSV)

def add_farmer(name, location, contact):
    df = get_farmers_data()
    new_id = df['id'].max() + 1 if not df.empty else 1
    new_farmer = pd.DataFrame([{"id": int(new_id), "name": name, "location": location, "contact": contact}])
    new_farmer.to_csv(FARMERS_CSV, mode='a', header=False, index=False)
    st.cache_data.clear()

# --- Buyer Functions ---
@st.cache_data
def get_buyers_data():
    initialize_csv(BUYERS_CSV, ["id", "name", "location", "contact"])
    return pd.read_csv(BUYERS_CSV)

def add_buyer(name, location, contact):
    df = get_buyers_data()
    new_id = df['id'].max() + 1 if not df.empty else 1
    new_buyer = pd.DataFrame([{"id": int(new_id), "name": name, "location": location, "contact": contact}])
    new_buyer.to_csv(BUYERS_CSV, mode='a', header=False, index=False)
    st.cache_data.clear()

# --- Product Functions ---
@st.cache_data
def get_products_data():
    initialize_csv(PRODUCTS_CSV, ["id", "farmer_id", "product_name", "price", "quantity"])
    products_df = pd.read_csv(PRODUCTS_CSV)
    farmers_df = get_farmers_data()
    # Merge to include farmer's name for display
    if not products_df.empty and not farmers_df.empty:
        merged_df = pd.merge(products_df, farmers_df[['id', 'name']], left_on='farmer_id', right_on='id', how='left')
        merged_df.rename(columns={'name': 'farmer_name'}, inplace=True)
        return merged_df.drop(columns=['id_y']).rename(columns={'id_x': 'id'})
    return products_df


def add_product(farmer_id, product_name, price, quantity):
    df = pd.read_csv(PRODUCTS_CSV) # Read without cache to get latest for ID
    new_id = df['id'].max() + 1 if not df.empty else 1
    new_product = pd.DataFrame([{
        "id": int(new_id), "farmer_id": int(farmer_id), "product_name": product_name, 
        "price": float(price), "quantity": int(quantity)
    }])
    new_product.to_csv(PRODUCTS_CSV, mode='a', header=False, index=False)
    st.cache_data.clear()

# --- Order Functions ---
@st.cache_data
def get_orders_data():
    initialize_csv(ORDERS_CSV, ["order_id", "product_id", "buyer_id", "farmer_id", "quantity", "status"])
    return pd.read_csv(ORDERS_CSV)

def add_order(product_id, buyer_id, farmer_id, quantity):
    df = get_orders_data()
    new_id = df['order_id'].max() + 1 if not df.empty else 1
    new_order = pd.DataFrame([{
        "order_id": int(new_id), "product_id": int(product_id), "buyer_id": int(buyer_id),
        "farmer_id": int(farmer_id), "quantity": int(quantity), "status": "Pending"
    }])
    new_order.to_csv(ORDERS_CSV, mode='a', header=False, index=False)
    st.cache_data.clear()

def update_order_status(order_id, new_status):
    df = pd.read_csv(ORDERS_CSV)
    df.loc[df['order_id'] == order_id, 'status'] = new_status
    df.to_csv(ORDERS_CSV, index=False)
    st.cache_data.clear()

# --- Chat Functions ---
@st.cache_data
def get_chat_history(product_id, buyer_id, farmer_id):
    initialize_csv(CHATS_CSV, ["chat_id", "product_id", "sender_id", "receiver_id", "message", "timestamp"])
    df = pd.read_csv(CHATS_CSV)
    # Filter for the specific conversation
    return df[
        (df['product_id'] == product_id) & 
        (((df['sender_id'] == buyer_id) & (df['receiver_id'] == farmer_id)) |
         ((df['sender_id'] == farmer_id) & (df['receiver_id'] == buyer_id)))
    ].sort_values(by="timestamp")

def add_chat_message(product_id, sender_id, receiver_id, message):
    df = pd.read_csv(CHATS_CSV)
    new_id = df['chat_id'].max() + 1 if not df.empty else 1
    new_message = pd.DataFrame([{
        "chat_id": int(new_id), "product_id": int(product_id), "sender_id": int(sender_id),
        "receiver_id": int(receiver_id), "message": message, "timestamp": time.time()
    }])
    new_message.to_csv(CHATS_CSV, mode='a', header=False, index=False)
    st.cache_data.clear()
