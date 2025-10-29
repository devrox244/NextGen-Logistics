import altair as alt
import pandas as pd

def completed_pie_chart(completed_count: int, remaining_count: int):
    pie_data = pd.DataFrame({
        "Status": ["Completed", "Not Completed"],
        "Count": [completed_count, remaining_count]
    })
    
    pie_data['Percentage'] = (pie_data["Count"] / pie_data["Count"].sum())
    
    base = alt.Chart(pie_data).encode(
        theta=alt.Theta("Count", stack=True)
    )
    
    pie = base.mark_arc(outerRadius=120).encode(
        color=alt.Color("Status"),
        order=alt.Order("Percentage", sort="descending"),
        tooltip=["Status", "Count", alt.Tooltip("Percentage", format=".1%")]
    ).interactive()

    text = base.mark_text(radius=140).encode(
        text=alt.Text("Percentage", format=".1%"),
        order=alt.Order("Percentage", sort="descending"),
        color=alt.value("black")
    )
    
    chart = pie + text
    
    return chart

def get_delays_per_carrier_chart(completed_orders_df: pd.DataFrame):
    # Group by Carrier and sum the 'is_delayed' column
    carrier_delay_counts = completed_orders_df.groupby('Carrier')['is_delayed'].sum().reset_index()
    
    carrier_delay_counts = carrier_delay_counts.rename(
        columns={'is_delayed': 'Number of Delays'}
    )
    
    # Filter out carriers with 0 delays
    carrier_delay_counts = carrier_delay_counts[carrier_delay_counts['Number of Delays'] > 0]
    
    if carrier_delay_counts.empty:
        return None

    chart = alt.Chart(carrier_delay_counts).mark_bar().encode(
        x=alt.X('Carrier', title='Carrier'),
        y=alt.Y('Number of Delays', title='Total Number of Delays'),
        tooltip=['Carrier', 'Number of Delays']
    ).properties(
        title='Total Delays by Carrier'
    ).interactive()
    
    return chart

def get_orders_per_carrier_chart(completed_orders_df):
    """
    Creates an Altair bar chart showing the total number of orders
    allotted to each carrier.
    
    Args:
        completed_orders_df (pd.DataFrame): DataFrame containing
                                            only completed orders.
    
    Returns:
        alt.Chart: An Altair chart object.
    """
    # Group by Carrier and count the number of orders (e.g., by size)
    carrier_order_counts = completed_orders_df.groupby('Carrier').size().reset_index()
    
    # Rename columns for clarity in the chart
    carrier_order_counts = carrier_order_counts.rename(
        columns={0: 'Total Orders'}
    )
    
    if carrier_order_counts.empty:
        return None

    # Create the Altair chart
    chart = alt.Chart(carrier_order_counts).mark_bar(color='steelblue').encode(
        x=alt.X('Carrier', title='Carrier', sort='-y'), # Sort descending by count
        y=alt.Y('Total Orders', title='Total Number of Orders'),
        tooltip=['Carrier', 'Total Orders']
    ).properties(
        title='Total Orders Allotted by Carrier'
    ).interactive()
    
    return chart

def get_delay_rate_per_carrier_chart(completed_orders_df):
    """
    Creates an Altair bar chart showing the percentage of delayed orders
    for each carrier.
    
    Args:
        completed_orders_df (pd.DataFrame): DataFrame containing
                                            only completed orders.
    
    Returns:
        alt.Chart: An Altair chart object.
    """
    # Group by Carrier and calculate the *mean* of 'is_delayed'
    # The mean of a 0/1 column is the percentage (rate)
    carrier_delay_rate = completed_orders_df.groupby('Carrier')['is_delayed'].mean().reset_index()
    
    # Create a new column for percentage formatting
    carrier_delay_rate['Delay Rate (%)'] = carrier_delay_rate['is_delayed'] * 100
    
    if carrier_delay_rate.empty:
        return None

    # Create the Altair chart
    chart = alt.Chart(carrier_delay_rate).mark_bar(color='crimson').encode(
        x=alt.X('Carrier', title='Carrier', sort='-y'), # Sort descending by rate
        y=alt.Y('Delay Rate (%)', title='Delay Rate (%)'),
        tooltip=[
            'Carrier', 
            alt.Tooltip('is_delayed', title='Delay Rate', format='.1%') # Format as %
        ]
    ).properties(
        title='Delay Rate % by Carrier'
    ).interactive()
    
    return chart