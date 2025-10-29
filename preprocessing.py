import pandas as pd
import streamlit as st

# Wrap data loading in a cached function
@st.cache_data
def load_data():
    """
    Loads, merges, and processes all logistics data.
    
    Returns:
        tuple: (in_transit_df, completed_df)
    """
    try:
        # reading relevant files
        orders_df = pd.read_csv(r"Case study internship data\orders.csv")
        delivery_df = pd.read_csv(r"Case study internship data\delivery_performance.csv")
        routes_df = pd.read_csv(r"Case study internship data\routes_distance.csv")
        
    except FileNotFoundError as e:
        st.error(f"Error loading data: {e}. Make sure your file paths are correct.")
        return pd.DataFrame(), pd.DataFrame()

    # identifying relevant columnns
    required_orders = orders_df[["Order_ID", "Order_Date", "Priority", "Origin", "Destination"]]
    required_delivery = delivery_df[["Order_ID", "Promised_Delivery_Days", "Actual_Delivery_Days", "Delivery_Status", "Quality_Issue", "Carrier"]]
    required_routes = routes_df[["Order_ID", "Route", "Weather_Impact"]]

    # merging orders and delivery
    main_df = pd.merge(
        required_orders,
        required_delivery,
        how="left",
        on="Order_ID"
    )

    # final df required
    main_df = pd.merge(
        main_df,
        required_routes,
        how="left",
        on="Order_ID"
    )

    # replacing NaN values
    main_df["Weather_Impact"] = main_df["Weather_Impact"].fillna("Perfect Weather")

    # all orders that havent been dispatched yet
    in_transit_df = main_df[main_df["Delivery_Status"].isna() == True][["Order_ID", "Order_Date", "Priority", "Origin", "Destination"]]

    # all completed orders
    completed_df = main_df[main_df["Delivery_Status"].isna() == False].copy()
    
    # Your logic for is_delayed is great and simpler
    completed_df["is_delayed"] = (completed_df["Delivery_Status"] != "On-Time").astype(int)
    
    return in_transit_df, completed_df