import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import math

st.set_page_config(page_title="T212 Portfolio Simulator", layout="wide")
st.title("📈 Trading 212 Monte Carlo Projection Dashboard")

# Sidebar Controls
st.sidebar.header("Simulation Settings")
monthly_deposit = st.sidebar.slider("Monthly Deposit (£)", min_value=10, max_value=1000, value=100, step=10)
initial_pot = st.sidebar.number_input("Current Portfolio Value (£)", min_value=0.0, value=79.08, step=10.0)
simulations = st.sidebar.slider("Simulation Runs", min_value=500, max_value=5000, value=2000, step=500)

# Portfolio Holdings
holdings = [
    {"ticker": "CRWD", "name": "CrowdStrike", "weight": 0.25, "ret": 0.400, "vol": 0.469},
    {"ticker": "MSTR", "name": "Strategy", "weight": 0.25, "ret": 0.381, "vol": 0.600},
    {"ticker": "BAL", "name": "BAL", "weight": 0.20, "ret": 0.080, "vol": 0.180},
    {"ticker": "RRL", "name": "RRL", "weight": 0.15, "ret": 0.080, "vol": 0.180},
    {"ticker": "KO", "name": "Coca-Cola", "weight": 0.10, "ret": 0.135, "vol": 0.166},
    {"ticker": "AMZN", "name": "Amazon", "weight": 0.05, "ret": 0.228, "vol": 0.321}
]

# Monte Carlo Engine (Geometric Brownian Motion)
def run_simulation(initial_val, monthly_contrib, annual_ret, annual_vol, years):
    months = years * 12
    dt = 1.0 / 12.0
    drift = (annual_ret - 0.5 * (annual_vol ** 2)) * dt
    vol_step = annual_vol * math.sqrt(dt)

    z = np.random.standard_normal((simulations, months))
    growth_factors = np.exp(drift + vol_step * z)

    pots = np.zeros(simulations) + initial_val
    for m in range(months):
        pots = np.maximum(0.0, (pots + monthly_contrib) * growth_factors[:, m])

    invested = initial_val + (monthly_contrib * months)
    return invested, np.percentile(pots, 10), np.percentile(pots, 50), np.percentile(pots, 90)

# Combined metrics
blended_ret = sum(h["weight"] * h["ret"] for h in holdings)
blended_vol = sum(h["weight"] * h["vol"] for h in holdings) * 0.85

horizons = [5, 10, 15, 20]
results = []
for y in horizons:
    inv, p10, p50, p90 = run_simulation(initial_pot, monthly_deposit, blended_ret, blended_vol, y)
    results.append({
        "Horizon": f"{y} Years",
        "Invested (£)": f"£{inv:,.0f}",
        "P10 Bear (£)": f"£{p10:,.0f}",
        "P50 Median (£)": f"£{p50:,.0f}",
        "P90 Bull (£)": f"£{p90:,.0f}",
        "Median Profit (£)": f"£{(p50 - inv):,.0f}"
    })

# Render Table & Chart
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📊 Portfolio Projections")
    df = pd.DataFrame(results)
    st.dataframe(df, use_container_width=True, hide_index=True)

with col2:
    st.subheader("📈 Growth Trajectory")
    fig = go.Figure()
    years_plot = [5, 10, 15, 20]
    p10_vals = [float(r["P10 Bear (£)"].replace("£","").replace(",","")) for r in results]
    p50_vals = [float(r["P50 Median (£)"].replace("£","").replace(",","")) for r in results]
    p90_vals = [float(r["P90 Bull (£)"].replace("£","").replace(",","")) for r in results]

    fig.add_trace(go.Scatter(x=years_plot, y=p90_vals, name='P90 (Bull)', line=dict(color='green', dash='dot')))
    fig.add_trace(go.Scatter(x=years_plot, y=p50_vals, name='P50 (Median)', line=dict(color='blue', width=3)))
    fig.add_trace(go.Scatter(x=years_plot, y=p10_vals, name='P10 (Bear)', line=dict(color='red', dash='dot')))
    fig.update_layout(xaxis_title="Years", yaxis_title="Portfolio Value (£)", margin=dict(l=0, r=0, t=20, b=0))
    st.plotly_chart(fig, use_container_width=True)