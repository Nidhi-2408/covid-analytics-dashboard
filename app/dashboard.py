import sys
import os
import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine

# project root to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.utils import get_database_connection_string

# Page configuration
st.set_page_config(
    page_title="COVID-19 Dashboard",
    page_icon="🌍",
    layout="wide"
)

# Title and description
st.title("🌍 COVID-19 Global Dashboard")
st.markdown("Real-time tracking of COVID-19 statistics from around the world")

def load_data():
    """Load data from SQLite database"""
    try:
        connection_string = get_database_connection_string()
        engine = create_engine(connection_string)
        query = "SELECT * FROM covid_global_data"
        df = pd.read_sql(query, engine)
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()

def main():
    """Main function to run the Streamlit app."""
    # Load data with spinner
    with st.spinner("Loading data..."):
        df = load_data()

    if df.empty:
        st.warning("No data found. Please run the ETL pipeline first.")
        st.stop()

    # Show basic info
    st.success(f"✅ Loaded data for {len(df)} countries")

    # Top metrics
    st.subheader("📊 Global Overview")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Countries", len(df['country'].unique()))

    with col2:
        st.metric("Total Cases", f"{df['total_cases'].sum():,}")

    with col3:
        st.metric("Total Deaths", f"{df['total_deaths'].sum():,}")

    with col4:
        st.metric("Active Cases", f"{df['estimated_active'].sum():,}")

    # Interactive filters
    st.subheader("🔍 Explore the Data")

    continent_filter = st.multiselect(
        "Select Continents:",
        options=sorted(df['continent'].unique()),
        default=sorted(df['continent'].unique())
    )

    metric_choice = st.selectbox(
        "Choose Metric:",
        options=['total_cases', 'total_deaths', 'estimated_active', 'cases_per_million']
    )

    if not metric_choice:
        st.warning("Please select a metric to display.")
        st.stop()

    # Filter data
    filtered_df = df[df['continent'].isin(continent_filter)]

    if filtered_df.empty:
        st.warning("Please select at least one continent to see the data.")
        st.stop()

    # World Map
    st.subheader("🗺️ World Map")
    try:
        fig_map = px.choropleth(
            filtered_df,
            locations="country_code",
            color=metric_choice,
            hover_name="country",
            title=f"Global COVID-19 {metric_choice.replace('_', ' ').title()}",
            color_continuous_scale="Blues"
        )
        st.plotly_chart(fig_map, use_container_width=True)
    except Exception as e:
        st.warning("Could not display world map. Showing data table instead.")

    # Top Countries
    st.subheader("🏆 Top 10 Countries")
    top_countries = filtered_df.nlargest(10, metric_choice)

    col1, col2 = st.columns(2)

    with col1:
        fig_bar = px.bar(
            top_countries,
            x=metric_choice,
            y='country',
            orientation='h',
            title=f"Top 10 by {metric_choice.replace('_', ' ').title()}"
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    with col2:
        # Data table
        st.dataframe(
            top_countries[['country', 'continent', metric_choice, 'population']],
            use_container_width=True
        )

    # Raw data preview
    with st.expander("View All Data"):
        st.dataframe(filtered_df, use_container_width=True)

    # View Data for a Specific Country
    st.subheader("🌍 View Data by Country")
    country_to_view = st.selectbox("Select a Country:", options=sorted(filtered_df['country'].unique()))
    if country_to_view:
        st.write(filtered_df[filtered_df['country'] == country_to_view])

    # Custom Line Chart
    st.subheader("📈 Custom Comparison")
    x_axis = st.selectbox("Choose X-axis:", options=filtered_df.columns, index=list(filtered_df.columns).index('total_cases'))
    y_axis = st.selectbox("Choose Y-axis:", options=filtered_df.columns, index=list(filtered_df.columns).index('total_deaths'))

    if x_axis and y_axis:
        fig_line = px.line(
            filtered_df.sort_values(by=x_axis),
            x=x_axis,
            y=y_axis,
            hover_name='country',
            title=f"{y_axis.replace('_', ' ').title()} vs. {x_axis.replace('_', ' ').title()}"
        )
        st.plotly_chart(fig_line, use_container_width=True)

    # Footer
    st.markdown("---")
    st.caption("Built with Python, Streamlit, and Plotly | Data source: disease.sh API")

if __name__ == "__main__":
    main()
