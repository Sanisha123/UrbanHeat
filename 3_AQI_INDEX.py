import streamlit as st
import pandas as pd
import plotly.express as px

# Set page configuration
st.set_page_config(
    page_title="Clean Air For India",
    page_icon="🌬️",
    layout="wide"
)

st.markdown("""
<style>
    /* CSS for enhanced AQI Index page */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    .aqi-header {
        background: linear-gradient(135deg, #1A2980, #26D0CE);
        padding: 2.5rem;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
    }
    
    .aqi-title {
        font-size: 3.5rem;
        font-weight: 800;
        margin: 0;
        text-transform: uppercase;
        letter-spacing: 2px;
    }
    
    .aqi-subtitle {
        font-size: 1.2rem;
        font-weight: 300;
        opacity: 0.9;
        margin-top: 0.5rem;
    }
    
    .info-card {
        background: rgba(30, 41, 59, 0.4);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        transition: all 0.3s ease;
    }
    
    .info-card:hover {
        background: rgba(30, 41, 59, 0.8);
        border-color: rgba(38, 208, 206, 0.5);
        transform: translateY(-5px);
        box-shadow: 0 10px 20px rgba(0, 0, 0, 0.15);
    }
    
    .info-title {
        color: #26D0CE;
        font-size: 1.3rem;
        font-weight: 600;
        margin-bottom: 0.8rem;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    
    .info-text {
        color: #E2E8F0;
        font-size: 0.95rem;
        line-height: 1.6;
    }
    
    .tag {
        background: rgba(38, 208, 206, 0.2);
        color: #26D0CE;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
        display: inline-block;
        margin-top: 10px;
    }
</style>

<div class="aqi-header">
    <h1 class="aqi-title">Air Quality Index</h1>
    <p class="aqi-subtitle">Exploring Pollutants, Trends & Clean Air Policies in India 🇮🇳</p>
</div>
""", unsafe_allow_html=True)

# Add an expandable section with multiple subsections styled nicely
with st.expander("📚 Discover More: Project Info & Policies", expanded=False):
    st.markdown("""
    <div class="info-card">
        <div class="info-title"><span>🎯</span> About The Project</div>
        <div class="info-text">This project is an interactive visualization of air quality data for cities in India. The goal of this project is to provide an accessible and informative way for people to explore air quality data and learn more about public policies.</div>
    </div>
    
    <div class="info-card">
        <div class="info-title"><span>😷</span> Air Quality in India</div>
        <div class="info-text">Air quality in India is a vital issue due to its severe health impacts, including respiratory diseases, environmental degradation, and economic losses. Sustained efforts are crucial to mitigate the broad spectrum of issues stemming from poor air quality amidst rapid urbanization and industrialization.</div>
    </div>
    
    <div class="info-card">
        <div class="info-title"><span>🌱</span> Clean Air for India</div>
        <div class="info-text">By providing accessible air quality information, we aim to enhance awareness and create a way for people to collaborate effectively. This approach fosters informed actions, empowering individuals to collectively contribute to improving air quality.</div>
    </div>
    
    <div class="info-card">
        <div class="info-title"><span>📊</span> Dataset</div>
        <div class="info-text">
            The data originates from <b>"Air Quality Data in India (2015 - 2020)"</b>. <br>
            <a href="https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india?select=city_day.csv" target="_blank" style="color: #26D0CE; text-decoration: none; font-weight: bold;">View Dataset on Kaggle ↗</a>
        </div>
    </div>
    """, unsafe_allow_html=True)


# Load the air quality dataset with error handling
try:
    import os
    # Attempt to load the data from the relative path based on execution dir or file structure
    data_path = 'air_quality_data.csv'
    
    # Check current directory, if not, try adjusting relative to this file
    if not os.path.exists(data_path):
        data_path = os.path.join(os.path.dirname(__file__), '..', 'air_quality_data.csv')
        
    df = pd.read_csv(data_path)
    
    # Remove rows with missing values in the date column
    df = df.dropna(subset=['Date'])
    
    # Convert the date column to a datetime object
    df['Date'] = pd.to_datetime(df['Date'], format='%Y-%m-%d')
    
except FileNotFoundError:
    st.error("Data file not found. Please ensure 'air_quality_data.csv' exists in the current directory.")
    st.stop()
except Exception as e:
    st.error(f"Error loading data: {str(e)}")
    st.stop()

# ------------- City Selection -----------------
# Get unique cities from the data
cities = sorted(df['City'].unique())

# Create a selectbox widget to allow the user to select the city
selected_city = st.selectbox('Select city', cities)

# Filter the data to only include rows for the selected city
city_data = df[df['City'] == selected_city]

if city_data.empty:
    st.warning(f"No data available for {selected_city}.")
    st.stop()

# ------------- Pollutants Diagram -----------------
st.markdown(f"## Air Quality Pollutants in {selected_city}")

# Create a multiselect widget to allow the user to select the pollutants to display
available_pollutants = ['PM2.5', 'PM10', 'NO', 'NO2', 'NOx', 'NH3', 'CO', 'SO2', 'O3', 'Benzene', 'Toluene', 'Xylene']
pollutants = st.multiselect('Select pollutants', available_pollutants)

# Create a scatter plot to display the selected pollutants over time
if pollutants:
    # Filter out rows where all selected pollutants are NaN
    valid_pollutant_data = city_data.dropna(subset=pollutants, how='all')
    
    if not valid_pollutant_data.empty:
        chart_data = valid_pollutant_data.melt(
            id_vars=['Date', 'City'], 
            value_vars=pollutants, 
            var_name='pollutant', 
            value_name='level'
        )
        
        # Create an interactive scatter plot
        fig = px.scatter(
            chart_data, 
            x='Date', 
            y='level', 
            color='pollutant',
            title=f'Air Quality of {selected_city} - Selected Pollutants Over Time',
            labels={'level': 'Concentration', 'Date': 'Date'},
            hover_data=['pollutant', 'level', 'Date']
        )
        
        # Update the layout
        fig.update_layout(
            xaxis_title='Date',
            yaxis_title='Concentration Level',
            legend_title='Pollutant',
            height=500
        )
        
        # Show the plot
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning(f"No data available for the selected pollutants in {selected_city}.")
else:
    st.info('Please select at least one pollutant to display the chart.')

# ------------- Indicators Acceptable Levels -----------------
st.markdown(f'## Level of Air Pollutants in {selected_city}')

# Create a DataFrame with the acceptable levels of various air pollutants
data = {
    'Pollutant': ['PM2.5', 'PM10', 'NO', 'NO2', 'NOx', 'NH3', 'CO', 'SO2', 'O3', 'Benzene', 'Toluene', 'Xylene'],
    'Acceptable Level': [12, 50, 53, 100, 100, 100, 9, 75, 70, 5, 7.5, 150]
}
acceptable_levels = pd.DataFrame(data)

# Set the index of the acceptable_levels DataFrame to the 'Pollutant' column
acceptable_levels = acceptable_levels.set_index('Pollutant')

# Group the data by city and year
city_data['Year'] = city_data['Date'].dt.year
grouped = city_data.groupby(['City', 'Year'])

try:
    # Calculate the mean of each pollutant column
    annual_averages = grouped[available_pollutants].mean().round(1)
    
    # Reset the index to move the group labels into columns
    annual_averages = annual_averages.reset_index()
    
    # Melt the annual_averages DataFrame to create a long format table
    long_table = annual_averages.melt(
        id_vars=['City', 'Year'], 
        var_name='Pollutant', 
        value_name='Value'
    )
    
    # Filter the data to only include rows for the selected city
    long_table = long_table[long_table['City'] == selected_city]
    
    if not long_table.empty:
        # Pivot the long_table DataFrame to create a wide format table with columns for each year
        pollutant_table = long_table.pivot_table(
            index='Pollutant', 
            columns='Year', 
            values='Value'
        )
        
        # Reindex the pollutant_table DataFrame to match the order of pollutants in the acceptable_levels DataFrame
        pollutant_table = pollutant_table.reindex(acceptable_levels.index)
        
        # Add a column for the acceptable levels
        pollutant_table.insert(0, 'Acceptable Level', acceptable_levels['Acceptable Level'])
        
        # Style the table to highlight values that exceed the acceptable levels
        def highlight_exceeds(val, acceptable):
            if pd.isna(val) or pd.isna(acceptable):
                return ''
            return 'background-color: #ffcccc' if val > acceptable else ''
        
        # Apply the styling function
        styled_table = pollutant_table.style.apply(
            lambda row: [highlight_exceeds(val, row['Acceptable Level']) 
                        for val in row], 
            axis=1
        )
        
        # Display the styled table
        st.dataframe(styled_table, use_container_width=True)
    else:
        st.warning(f"No annual averages available for {selected_city}.")
        
except Exception as e:
    st.error(f"Error generating the pollutant table: {str(e)}")

# Add some spacing
st.markdown("---")

# Add information about air quality policies
st.markdown("## Air Quality Policies")
st.write("""
India has implemented several policies to combat air pollution:

1. **National Clean Air Programme (NCAP)**: Launched in 2019, it aims to reduce particulate matter pollution by 20-30% by 2024.

2. **Bharat Stage Emission Standards**: These are automotive emission standards to regulate air pollutants from vehicles.

3. **Pradhan Mantri Ujjwala Yojana**: A scheme to provide clean cooking fuel to women below the poverty line.

4. **National Air Quality Index (AQI)**: A tool to communicate air quality status to people in simple terms.
""")

