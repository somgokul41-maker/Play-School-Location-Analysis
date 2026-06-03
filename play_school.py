import streamlit as st
import pandas as pd

st.set_page_config(page_title="Play School Location Analysis", layout="wide")

st.title("📊 Play School Location Analysis - 2026 Prediction")

# Load datasets
try:
    df = pd.read_csv("output_2026_population.csv")
    ratings_df = pd.read_csv("School_Ratings.csv")
except:
    st.error("❌ File not found. Check file paths.")
    st.stop()

# Show raw data
st.subheader("📂 2026 Population Dataset")
st.dataframe(df)

# Demand Score
df["Demand_score"] = df["Children_2026"] / df["Population_2026"]

# Ratings processing
avg_rating = ratings_df.groupby("WARD NAME")["RATINGS"].mean().reset_index()
avg_rating.rename(columns={"RATINGS": "Avg_Rating"}, inplace=True)

# Merge
df = pd.merge(df, avg_rating, on="WARD NAME", how="left")

# Handle missing ratings
df["Avg_Rating"] = df["Avg_Rating"].fillna(0)

# Final Score (High demand + Low competition)
df["Final_score"] = df["Demand_score"] * (1 / (df["Avg_Rating"] + 0.1))

# Sort
final_df = df.sort_values(by="Final_score", ascending=False)

# Top recommendation
st.subheader("🏆 Best Location to Open Play School")
best = final_df.iloc[0]

st.success(f"""
Best Ward: {best['WARD NAME']}
- 👶 Children (2026): {best['Children_2026']}
- 👥 Population (2026): {best['Population_2026']}
- ⭐ Avg Rating: {round(best['Avg_Rating'],2)}
""")

# Top 3
st.subheader("🥇 Top 3 Recommended Wards")
st.dataframe(final_df.head(3))

# Full table
st.subheader("📋 All Ward Rankings")
st.dataframe(final_df)

# Visualization
st.subheader("📈 Demand vs Competition")

chart_data = final_df[["WARD NAME", "Demand_score", "Avg_Rating"]]
st.bar_chart(chart_data.set_index("WARD NAME"))

# Filter option
st.subheader("🔍 Filter by Minimum Children Population")

min_children = st.slider("Select minimum children (2026)", 0, int(df["Children_2026"].max()), 100)

filtered = final_df[final_df["Children_2026"] >= min_children]
st.dataframe(filtered)