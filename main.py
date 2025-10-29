import streamlit as st
from vizualizations import completed_pie_chart, get_delays_per_carrier_chart, get_orders_per_carrier_chart, get_delay_rate_per_carrier_chart
from preprocessing import load_data

# --- Load Data ---
new_orders, old_orders = load_data()

# --- App Layout ---
st.title("NextGen Logistics")
st.sidebar.title("Navigation Bar")

# --- Navigation (FIXED) ---
page = st.sidebar.radio("Go to:", [
    "Home", 
    "Analytics", 
    "Predictions"
])

# --- Page Definitions ---
def show_home():
    st.subheader("New Orders: In Transit")
    st.dataframe(new_orders, hide_index=True)

    st.subheader("Completed Orders")
    st.dataframe(old_orders, hide_index=True)

def show_analytics():
    # chart to show % orders completed and left
    st.subheader("Order Status Overview")
    pie_complete_chart = completed_pie_chart(len(old_orders), len(new_orders))
    st.altair_chart(pie_complete_chart, use_container_width=True)
    
    # chart to show orders given to each carrier
    st.subheader("Total Orders per Carrier")
    bar_orders_chart = get_orders_per_carrier_chart(old_orders)
    if bar_orders_chart:
        st.altair_chart(bar_orders_chart, use_container_width=True)
    else:
        st.info("No carrier data found in completed orders.")
    
    # chart to show orders delayed by each carrier
    st.subheader("Number of Delays per Carrier Used")
    bar_delays_chart = get_delays_per_carrier_chart(old_orders)
    
    if bar_delays_chart:
        st.altair_chart(bar_delays_chart, use_container_width=True)
    else:
        st.info("No delays found for any carriers.")
        
    # delay rate chart
    st.subheader("Delay Rate (%) per Carrier")
    bar_delay_rate_chart = get_delay_rate_per_carrier_chart(old_orders)
    
    if bar_delay_rate_chart:
        st.altair_chart(bar_delay_rate_chart, use_container_width=True)
    else:
        st.info("Could not calculate delay rates.")
        
def show_predictions():
    st.subheader("🚀 Predictive Delivery Optimizer")
    st.markdown("Select an order's features to see its predicted delay risk and suggested actions.")
    
    if old_orders.empty:
        st.warning("No historical data available to populate predictors.")
        return

    # --- 1. Create Prediction Rules (Data-Driven) ---
    
    # Find high-risk carriers:
    # 1. Calculate carrier-specific delay rates
    carrier_rates = old_orders.groupby('Carrier')['is_delayed'].mean()
    # 2. Calculate the average delay rate across all orders
    avg_delay_rate = old_orders['is_delayed'].mean()
    # 3. A "high risk" carrier is one with a delay rate > 50% above average
    high_risk_carriers = carrier_rates[carrier_rates > (avg_delay_rate * 1.5)].index.tolist()
    
    # Find low-risk carriers (for recommendations)
    low_risk_carriers = carrier_rates[carrier_rates < avg_delay_rate].index.tolist()

    # --- REMOVED max_traffic ---

    # --- 2. Get User Inputs ---
    col1, col2, col3 = st.columns(3)
    
    with col1:
        carrier_options = old_orders['Carrier'].dropna().unique()
        selected_carrier = st.selectbox("Select Carrier:", options=carrier_options)
    
    with col2:
        weather_options = old_orders['Weather_Impact'].dropna().unique()
        selected_weather = st.selectbox("Select Weather:", options=weather_options)
    
    # --- UPDATED 3rd COLUMN ---
    with col3:
        # Use Priority as the third risk factor
        priority_options = old_orders['Priority'].dropna().unique()
        selected_priority = st.selectbox(
            "Select Priority:", 
            options=priority_options
        )
    
    st.markdown("---")

    # --- 3. Run Scoring Logic ---
    risk_score = 0
    reasons = []

    # Rule 1: Is it a high-risk carrier?
    if selected_carrier in high_risk_carriers:
        risk_score += 1
        reasons.append(f"Uses high-risk carrier ({selected_carrier})")

    # Rule 2: Is there bad weather?
    if selected_weather != "Perfect Weather":
        risk_score += 1
        reasons.append(f"Poor weather conditions ({selected_weather})")

    # --- UPDATED RULE 3 ---
    # Rule 3: Is it high priority?
    # We assume 'Express' is the highest risk
    if selected_priority == "Express":
        risk_score += 1
        reasons.append(f"High priority (Express)")

    # --- 4. Display Prediction & Corrective Actions ---
    
    st.subheader("Risk Assessment:")
    
    if risk_score >= 2:
        st.error(f"**Prediction: HIGH RISK of Delay** (Risk Score: {risk_score}/3)")
        st.warning(f"**Contributing Factors:** {', '.join(reasons)}")
        
        st.markdown("**Suggested Corrective Actions:**")
        st.markdown("- **Immediate:** Proactively notify the customer of a potential delay.")
        if selected_carrier in high_risk_carriers and len(low_risk_carriers) > 0:
            st.markdown(f"- **Optimize:** Re-route this order to a low-risk carrier (e.g., {low_risk_carriers[0]}).")
        # --- UPDATED ACTION ---
        if selected_priority == "Express":
             st.markdown("- **Optimize:** Consider downgrade to 'Standard' (with customer approval) or assign dedicated resources.")
             
    elif risk_score == 1:
        st.warning(f"**Prediction: MEDIUM RISK of Delay** (Risk Score: {risk_score}/3)")
        st.info(f"**Contributing Factor:** {reasons[0]}")
        
        st.markdown("**Suggested Corrective Actions:**")
        st.markdown("- **Immediate:** Flag order for active monitoring by logistics team.")
        
    else:
        st.success(f"**Prediction: LOW RISK of Delay** (Risk Score: {risk_score}/3)")
        st.markdown("**Suggested Corrective Actions:**")
        st.markdown("- **Standard:** No action needed. Standard monitoring.")

# --- Page Routing ---
if new_orders.empty and old_orders.empty:
    st.error("Data could not be loaded. Please check file paths in preprocessing.py")
else:
    if page == "Home":
        show_home()
    elif page == "Analytics":
        show_analytics()
    elif page == "Predictions":
        show_predictions()