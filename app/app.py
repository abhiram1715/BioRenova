import sys
import os
import streamlit as st
import pandas as pd
import altair as alt

# Add project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.fetch_pubmed import fetch_pubmed_abstracts
from src.score_drugs import score_drugs_from_abstracts
from src.dummy_drugs import dummy_drugs
from src.drug_database import drugbank_drugs, pubchem_drugs

# -------------------------------
# Page Config
# -------------------------------
st.set_page_config(
    page_title="BioReNova – Alzheimer’s Drug Repurposing",
    page_icon="🧠",
    layout="wide"
)

# -------------------------------
# Header
# -------------------------------
st.title(" BioReNova: Drug Repurposing for Alzheimer’s")
st.markdown("### Accelerating drug discovery with AI + PubMed mining")
st.markdown("---")

# -------------------------------
# Sidebar Inputs
# -------------------------------
st.sidebar.header("⚙️ Controls")
disease = st.sidebar.text_input("Enter Disease Name", value="Alzheimer's Disease")
max_results = st.sidebar.slider("Number of PubMed abstracts", 10, 500, 100, step=10)
min_score = st.sidebar.slider("Minimum Drug Score", 0.0, 1.0, 0.5, 0.05)

# -------------------------------
# Run Analysis Button
# -------------------------------
if st.sidebar.button("🔍 Find Candidates"):

    # Fetch abstracts
    with st.spinner("Fetching abstracts from PubMed..."):
        abstracts = fetch_pubmed_abstracts(disease, max_results=max_results)
    st.success(f"✅ Retrieved {len(abstracts)} abstracts for **{disease}**")

    # Combine all drug sources
    all_drugs = dummy_drugs + drugbank_drugs + pubchem_drugs

    # Score and rank drugs
    ranked = score_drugs_from_abstracts(abstracts, all_drugs)

    # Filter by minimum score
    filtered_ranked = ranked[ranked["Score"] >= min_score]

    # -------------------------------
    # Tabs for Results
    # -------------------------------
    tab1, tab2, tab3 = st.tabs(["📈 Ranked Drugs", "📜 Abstracts Preview", "📊 Charts & Stats"])

    # Tab 1: Ranked Drugs
    with tab1:
        st.subheader("Top Candidate Drugs")
        st.dataframe(filtered_ranked)

        # Download CSV
        csv = filtered_ranked.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Filtered Results as CSV",
            data=csv,
            file_name="filtered_ranked_drugs.csv",
            mime="text/csv"
        )

    # Tab 2: Abstracts Preview
    with tab2:
        st.subheader("Sample PubMed Abstracts")
        for i, abs_text in enumerate(abstracts[:10], start=1):
            st.markdown(f"**{i}.** {abs_text}")
            st.markdown("---")

    # Tab 3: Charts & Stats
    with tab3:
        st.subheader("Summary & Visualization")
        st.write(f"Total Abstracts: {len(abstracts)}")
        st.write(f"Candidate Drugs (All Sources): {len(all_drugs)}")
        st.write(f"Ranked Drugs Above Threshold: {len(filtered_ranked)}")

        # Top 10 Drugs Chart
        top10 = filtered_ranked.head(10)
        if not top10.empty:
            chart = alt.Chart(top10).mark_bar().encode(
                x='Drug',
                y='Score',
                tooltip=['Drug', 'Score']
            ).interactive()
            st.altair_chart(chart, use_container_width=True)
        else:
            st.info("No drugs above the selected minimum score.")

else:
    st.info("👈 Enter a disease and click *Find Candidates* in the sidebar to begin.")
