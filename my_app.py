#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Nov 24 19:33:35 2026

@author: dina.deifallah
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path


# Page configuration, title and data source
st.set_page_config(page_title="World Happiness Report", page_icon="🌐", layout='wide')
st.title("🌍 World Happiness Dashboard")
st.caption("Source: World Happiness Report 2023 | Kaggle")

# Data Ingestion
DATA = Path(__file__).parent.parent / "data" / "world_happiness_2023.csv"
df = pd.read_csv(DATA)

df.columns = ['Country','Region','Score','GDP','Social_Support',
              'Life_Expectancy','Freedom','Generosity','Corruption']

# Side bar filters
with st.sidebar:
    st.header("Filters")
    regions = ['All Regions'] + sorted(df['Region'].unique().tolist())
    selected_region = st.selectbox("Region", regions)
    top_n = st.slider("Show top N", 5, 25, 15)
    

# filter data by region and top_n
filtered = df if selected_region == 'All Regions' else df[df['Region'] == selected_region]
top = filtered.nlargest(top_n, 'Score').sort_values('Score')

# KPI row 
col1, col2, col3 = st.columns(3)
col1.metric("Countries", len(filtered))
col2.metric("Avg Score", f"{filtered['Score'].mean():.2f}",
            f"{filtered['Score'].mean()-df['Score'].mean():+.2f} vs global")
col3.metric("Happiest", filtered.nlargest(1,'Score')['Country'].values[0])

st.divider()

# create top bar chart
fig = px.bar(top, x='Score', y='Country', orientation='h',
             labels={'Score': 'Happiness Score (0–10)', 'Country': ''},
             template='plotly_white', title=f'Happiest {top_n} Countries in 2023 - {selected_region}')

fig.update_layout(title_font=dict(family='Arial', size=13, color='slategrey'),
                  xaxis=dict(range=[0, 8.0]))


st.plotly_chart(fig, width='stretch', height=600) 

st.divider()

# ── NEW: diverging chart — each region's average score vs the global average ──
global_avg = df['Score'].mean()
region_avg = (df.groupby('Region')['Score'].mean() - global_avg).reset_index(name='Diff')
region_avg = region_avg.sort_values('Diff')

fig2 = px.bar(region_avg, x='Diff', y='Region', orientation='h',
              color='Diff',
              color_continuous_scale='RdBu',          # diverging: red = below, blue = above
              color_continuous_midpoint=0,            # white = global average
              labels={'Diff': 'Difference from global average', 'Region': ''},
              template='plotly_white',
              title='Western Europe and North America & ANZ sit furthest above the global average — South Asia and Sub-Saharan Africa fall furthest below')

fig2.update_layout(title_font=dict(family='Arial', size=13, color='slategrey'),
                   coloraxis_showscale=False)

# midpoint line + annotation
fig2.add_vline(x=0, line_dash='dash', line_color='grey',
               annotation=dict(text=f'Global average = {global_avg:.2f}',
                               font=dict(color='grey', size=12),
                               xanchor='left', yanchor='bottom', xshift=6))

st.plotly_chart(fig2, width='stretch', height=500)

st.divider()
st.caption("Built with Streamlit + Plotly")