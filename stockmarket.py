import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta

# --- Page Configuration ---
st.set_page_config(
    page_title="Stock Market Dashboard",
    page_icon="📈",
    layout="wide"
)

# --- App Title and Description ---
st.title("📈 Real-Time Stock Market Dashboard")
st.markdown("""
This interactive dashboard allows you to analyze real-time and historical stock market data. 
Enter a stock ticker symbol to get started.
""")

# --- Sidebar for User Input ---
st.sidebar.header("User Input")
# Use a session state to remember the last ticker
if 'ticker' not in st.session_state:
    st.session_state.ticker = 'AAPL'

ticker_symbol = st.sidebar.text_input(
    "Enter Stock Ticker", 
    st.session_state.ticker
).upper()
st.session_state.ticker = ticker_symbol

# --- Date Range Selection ---
today = datetime.today()
start_date = st.sidebar.date_input(
    'Start date', 
    today - timedelta(days=365*2) # Default to two years ago
)
end_date = st.sidebar.date_input(
    'End date', 
    today
)

# --- Fetching Stock Data ---
try:
    # Get stock data
    stock_data = yf.Ticker(ticker_symbol)
    
    # Get historical market data
    history = stock_data.history(start=start_date, end=end_date)
    
    if history.empty:
        st.error("No data found for the selected ticker and date range. Please check the ticker or adjust the dates.")
    else:
        # Get company info
        info = stock_data.info

        # --- Display Company Information ---
        st.subheader(f"Displaying data for: {info.get('longName', 'N/A')} ({info.get('symbol', ticker_symbol)})")

        # Use columns for a cleaner layout
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Last Close Price", f"${history['Close'].iloc[-1]:.2f}")
            st.metric("Market Cap", f"${info.get('marketCap', 0)/1e9:.2f}B")
        with col2:
            st.metric("52 Week High", f"${info.get('fiftyTwoWeekHigh', 0):.2f}")
            st.metric("52 Week Low", f"${info.get('fiftyTwoWeekLow', 0):.2f}")
        with col3:
            st.metric("Volume", f"{info.get('volume', 0):,}")
            st.metric("P/E Ratio", f"{info.get('trailingPE', 0):.2f}")
        
        st.markdown("---")
        
        # --- Interactive Candlestick Chart ---
        st.subheader("Stock Price Analysis")
        
        fig = go.Figure()
        
        # Candlestick trace
        fig.add_trace(go.Candlestick(
            x=history.index,
            open=history['Open'],
            high=history['High'],
            low=history['Low'],
            close=history['Close'],
            name='Price'
        ))
        
        # Moving Averages
        history['MA20'] = history['Close'].rolling(window=20).mean()
        history['MA50'] = history['Close'].rolling(window=50).mean()
        
        fig.add_trace(go.Scatter(
            x=history.index, 
            y=history['MA20'], 
            mode='lines', 
            name='20-Day MA',
            line=dict(color='orange', width=1.5)
        ))
        
        fig.add_trace(go.Scatter(
            x=history.index, 
            y=history['MA50'], 
            mode='lines', 
            name='50-Day MA',
            line=dict(color='purple', width=1.5)
        ))
        
        fig.update_layout(
            title=f'{info.get("longName", ticker_symbol)} Candlestick Chart',
            xaxis_title='Date',
            yaxis_title='Stock Price (USD)',
            xaxis_rangeslider_visible=False, # Hides the range slider
            template='plotly_dark',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        st.plotly_chart(fig, use_container_width=True)

        # --- Volume Chart ---
        st.subheader("Trading Volume")
        
        volume_fig = go.Figure()
        volume_fig.add_trace(go.Bar(
            x=history.index, 
            y=history['Volume'],
            name='Volume',
            marker_color='lightblue'
        ))
        
        volume_fig.update_layout(
            title=f'{info.get("longName", ticker_symbol)} Trading Volume',
            xaxis_title='Date',
            yaxis_title='Volume',
            template='plotly_dark'
        )
        
        st.plotly_chart(volume_fig, use_container_width=True)
        
        # --- Company Business Summary ---
        with st.expander("About the Company"):
            st.write(info.get('longBusinessSummary', 'No business summary available.'))

except Exception as e:
    st.error(f"An error occurred: {e}. This could be due to an invalid ticker symbol or a network issue. Please try another ticker like 'GOOGL', 'MSFT', or 'TSLA'.")

# --- Footer ---
st.markdown("---")
st.markdown("Data provided by [Yahoo Finance](https://finance.yahoo.com/).")
