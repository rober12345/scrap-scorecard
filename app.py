import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# -------------------------------------------------
# Page setup
# -------------------------------------------------
st.set_page_config(page_title="SCRAP Scorecard", layout="wide")

# -------------------------------------------------
# Header inputs
# -------------------------------------------------
st.title("📊 SCRAP Week Report")

col1, col2 = st.columns(2)
with col1:
    week_label = st.text_input("Week", "Week 19")
with col2:
    date_range = st.text_input("Date range", "19–23 Jan 2026")

st.subheader(f"📊 SCRAP REPORT — {week_label} ({date_range})")

st.markdown(
    """
**Instructions**
1. Fill the yellow tables  
2. Click **📊 CHARTS**  
3. Update data and regenerate endlessly  
"""
)

# -------------------------------------------------
# Helper: empty table
# -------------------------------------------------
def empty_table():
    return pd.DataFrame({
        "Project": [""] * 5,
        "Approved Units": [0] * 5,
        "pcs per assy": [0] * 5,
        "Scrap pcs": [0] * 5,
    })

# -------------------------------------------------
# Session state (never saved)
# -------------------------------------------------
if "cut" not in st.session_state:
    st.session_state.cut = empty_table()
    st.session_state.stitch = empty_table()
    st.session_state.assy = empty_table()

# -------------------------------------------------
# 🟨 DATA ENTRY TABLES
# -------------------------------------------------
st.divider()
st.subheader("✂️ CUT PROCESS")
st.session_state.cut = st.data_editor(
    st.session_state.cut,
    key="cut_editor",
    num_rows="fixed",
    use_container_width=True
)

st.subheader("🧵 STITCH PROCESS")
st.session_state.stitch = st.data_editor(
    st.session_state.stitch,
    key="stitch_editor",
    num_rows="fixed",
    use_container_width=True
)

st.subheader("🔩 ASSY PROCESS")
st.session_state.assy = st.data_editor(
    st.session_state.assy,
    key="assy_editor",
    num_rows="fixed",
    use_container_width=True
)

# -------------------------------------------------
# Calculations
# -------------------------------------------------
def calculate(df):
    df = df.copy()
    df["Total OK"] = df["Approved Units"] * df["pcs per assy"]
    df["Scrap %"] = (
        df["Scrap pcs"] / df["Total OK"]
    ).replace([float("inf"), -float("inf")], 0).fillna(0) * 100
    return df

cut_calc = calculate(st.session_state.cut)
stitch_calc = calculate(st.session_state.stitch)
assy_calc = calculate(st.session_state.assy)

def totals(df):
    ok = df["Total OK"].sum()
    scrap = df["Scrap pcs"].sum()
    pct = (scrap / ok * 100) if ok > 0 else 0
    return ok, scrap, pct

cut_ok, cut_scrap, cut_pct = totals(cut_calc)
st_ok, st_scrap, st_pct = totals(stitch_calc)
as_ok, as_scrap, as_pct = totals(assy_calc)

summary = pd.DataFrame({
    "Process": ["CUT", "STITCH", "ASSY"],
    "Scrap %": [cut_pct, st_pct, as_pct]
})

# -------------------------------------------------
# 📊 CHARTS BUTTON
# -------------------------------------------------
st.divider()
show_charts = st.button("📊 CHARTS")

if show_charts:

    # ---------------------------------------------
    # Chart 1 — Scrap Rate by Process
    # ---------------------------------------------
    st.subheader("📊 Scrap Rate by Process")

    fig1, ax1 = plt.subplots(figsize=(6, 4))
    bars1 = ax1.bar(summary["Process"], summary["Scrap %"])

    ax1.set_ylabel("Scrap %")
    ax1.set_ylim(0, max(2, summary["Scrap %"].max() + 0.5))
    ax1.grid(axis="y", linestyle=":", alpha=0.5)

    for bar in bars1:
        height = bar.get_height()
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            height + 0.05,
            f"{height:.2f}%",
            ha="center",
            fontsize=10,
            weight="bold"
        )

    st.pyplot(fig1)

    # ---------------------------------------------
    # Chart 2 — Scrap % per Project
    # ---------------------------------------------
    st.subheader("📈 Scrap % per Project")

    all_projects = pd.concat([
        cut_calc,
        stitch_calc,
        assy_calc
    ], ignore_index=True)

    all_projects = all_projects[all_projects["Project"] != ""]

    proj = all_projects.groupby("Project", as_index=False).agg(
        Total_OK=("Total OK", "sum"),
        Scrap_pcs=("Scrap pcs", "sum"),
    )

    proj["Scrap %"] = (
        proj["Scrap_pcs"] / proj["Total_OK"]
    ).replace([float("inf"), -float("inf")], 0).fillna(0) * 100

    fig2, ax2 = plt.subplots(figsize=(8, 4))
    bars2 = ax2.bar(proj["Project"], proj["Scrap %"])

    ax2.set_ylabel("Scrap %")
    ax2.set_xlabel("Project")
    ax2.set_ylim(0, max(2, proj["Scrap %"].max() + 0.5))
    ax2.grid(axis="y", linestyle=":", alpha=0.5)
    plt.xticks(rotation=45)

    for bar in bars2:
        height = bar.get_height()
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            height + 0.05,
            f"{height:.2f}%",
            ha="center",
            fontsize=9,
            weight="bold"
        )

    st.pyplot(fig2)
