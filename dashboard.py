import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import numpy as np

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Drug Analysis Dashboard",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=DM+Mono&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }
    .main { background-color: #f4f6fb; }

    .kpi-card {
        background: white;
        border-radius: 14px;
        padding: 20px 24px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.06);
        border-left: 5px solid;
        margin-bottom: 8px;
    }
    .kpi-label { font-size: 13px; color: #6b7280; font-weight: 500; text-transform: uppercase; letter-spacing: 0.05em; }
    .kpi-value { font-size: 32px; font-weight: 700; margin-top: 4px; }

    .section-header {
        font-size: 17px;
        font-weight: 700;
        color: #1e293b;
        margin-bottom: 4px;
        padding-bottom: 6px;
        border-bottom: 2px solid #e2e8f0;
    }
    div[data-testid="stTabs"] button {
        font-size: 14px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# DATASET  (enriched)
# ─────────────────────────────────────────────
np.random.seed(42)
n = 60

diseases  = ["Fever", "Diabetes", "Cold", "Hypertension", "Asthma"]
drugs_map = {
    "Fever":        "Paracetamol",
    "Diabetes":     "Metformin",
    "Cold":         "Cetirizine",
    "Hypertension": "Amlodipine",
    "Asthma":       "Salbutamol",
}
effectiveness_map = {
    "Paracetamol": ["Good", "Excellent"],
    "Metformin":   ["Excellent"],
    "Cetirizine":  ["Good", "Average"],
    "Amlodipine":  ["Average", "Good"],
    "Salbutamol":  ["Good", "Excellent"],
}
side_effect_map = {
    "Paracetamol": "Low",
    "Metformin":   "Medium",
    "Cetirizine":  "Low",
    "Amlodipine":  "High",
    "Salbutamol":  "Medium",
}
dosage_map = {
    "Paracetamol": (500, 1000),
    "Metformin":   (500,  850),
    "Cetirizine":  ( 10,   20),
    "Amlodipine":  (  5,   10),
    "Salbutamol":  (100,  200),
}
cost_map = {
    "Paracetamol": (30,  80),
    "Metformin":   (60, 120),
    "Cetirizine":  (40,  90),
    "Amlodipine":  (80, 160),
    "Salbutamol":  (70, 140),
}

disease_col     = np.random.choice(diseases, n)
drug_col        = [drugs_map[d] for d in disease_col]
effectiveness_col = [np.random.choice(effectiveness_map[dr]) for dr in drug_col]
side_effect_col = [side_effect_map[dr] for dr in drug_col]
dosage_col      = [np.random.randint(*dosage_map[dr]) for dr in drug_col]
cost_col        = [np.random.randint(*cost_map[dr]) for dr in drug_col]
duration_col    = np.random.randint(3, 21, n)
recovery_col    = np.round(np.random.uniform(55, 99, n), 1)
bp_col          = np.random.randint(100, 160, n)
chol_col        = np.random.randint(150, 280, n)
age_col         = np.random.randint(18, 75, n)
gender_col      = np.random.choice(["Male", "Female"], n)

df = pd.DataFrame({
    "Patient_ID":      range(1, n + 1),
    "Age":             age_col,
    "Gender":          gender_col,
    "Disease":         disease_col,
    "Drug":            drug_col,
    "Dosage_mg":       dosage_col,
    "Duration_days":   duration_col,
    "Effectiveness":   effectiveness_col,
    "SideEffects":     side_effect_col,
    "Cost_INR":        cost_col,
    "Recovery_Rate":   recovery_col,
    "BloodPressure":   bp_col,
    "Cholesterol":     chol_col,
})

# ─────────────────────────────────────────────
# SIDEBAR FILTERS
# ─────────────────────────────────────────────
st.sidebar.image("https://img.icons8.com/fluency/48/medicine.png", width=40)
st.sidebar.title("Filters")

disease_filter = st.sidebar.multiselect(
    "Disease", df["Disease"].unique(), default=df["Disease"].unique()
)
gender_filter = st.sidebar.multiselect(
    "Gender", df["Gender"].unique(), default=df["Gender"].unique()
)
drug_filter = st.sidebar.multiselect(
    "Drug", df["Drug"].unique(), default=df["Drug"].unique()
)
age_range = st.sidebar.slider(
    "Age Range", int(df["Age"].min()), int(df["Age"].max()),
    (int(df["Age"].min()), int(df["Age"].max()))
)

fdf = df[
    df["Disease"].isin(disease_filter) &
    df["Gender"].isin(gender_filter) &
    df["Drug"].isin(drug_filter) &
    df["Age"].between(*age_range)
]

if fdf.empty:
    st.warning("⚠ No data matches your filters. Please adjust the sidebar.")
    st.stop()

# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.markdown("## 💊 Pharmaceutical Drug Analysis Dashboard")
st.caption("DADV Mini Project — Enriched dataset with 60 patients and 12 attributes")
st.markdown("---")

# ─────────────────────────────────────────────
# KPI CARDS
# ─────────────────────────────────────────────
k1, k2, k3, k4, k5, k6 = st.columns(6)
kpis = [
    (k1, "👥 Patients",       len(fdf),                                   "#6366f1"),
    (k2, "💊 Drugs",           fdf["Drug"].nunique(),                       "#10b981"),
    (k3, "🦠 Diseases",        fdf["Disease"].nunique(),                    "#f59e0b"),
    (k4, "📈 Avg Recovery %",  f"{fdf['Recovery_Rate'].mean():.1f}%",       "#3b82f6"),
    (k5, "💰 Avg Cost (₹)",    f"₹{fdf['Cost_INR'].mean():.0f}",           "#ec4899"),
    (k6, "⏱ Avg Duration",    f"{fdf['Duration_days'].mean():.1f}d",       "#8b5cf6"),
]
for col, label, val, color in kpis:
    col.markdown(f"""
    <div class="kpi-card" style="border-left-color:{color}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value" style="color:{color}">{val}</div>
    </div>""", unsafe_allow_html=True)

st.markdown("")

# ─────────────────────────────────────────────
# PALETTE
# ─────────────────────────────────────────────
PAL = ["#6366f1","#10b981","#f59e0b","#3b82f6","#ec4899","#8b5cf6"]
sns.set_theme(style="whitegrid", font="DM Sans")

def fig_style(ax, title=""):
    ax.set_title(title, fontsize=13, fontweight="bold", pad=10)
    ax.set_xlabel(ax.get_xlabel(), fontsize=11)
    ax.set_ylabel(ax.get_ylabel(), fontsize=11)
    ax.tick_params(labelsize=9)
    for spine in ["top","right"]:
        ax.spines[spine].set_visible(False)

# ─────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Overview", "💊 Drug & Effectiveness", "🔬 Clinical Metrics", "📋 Data Table"
])

# ══════════════════════════════════════════════
# TAB 1 — OVERVIEW
# ══════════════════════════════════════════════
with tab1:
    r1c1, r1c2 = st.columns(2)

    # Disease Distribution
    with r1c1:
        st.markdown('<p class="section-header">Disease Distribution</p>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(5.5, 3.8))
        counts = fdf["Disease"].value_counts()
        bars = ax.barh(counts.index, counts.values, color=PAL[:len(counts)], edgecolor="white", height=0.6)
        for bar, val in zip(bars, counts.values):
            ax.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height()/2,
                    str(val), va="center", fontsize=10, fontweight="bold")
        ax.set_xlabel("Count")
        fig_style(ax, "")
        ax.invert_yaxis()
        fig.tight_layout()
        st.pyplot(fig)

    # Gender Pie
    with r1c2:
        st.markdown('<p class="section-header">Gender Distribution</p>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(5.5, 3.8))
        gc = fdf["Gender"].value_counts()
        wedges, texts, autotexts = ax.pie(
            gc, labels=gc.index, autopct="%1.1f%%",
            colors=["#6366f1","#ec4899"], startangle=140,
            wedgeprops=dict(edgecolor="white", linewidth=2)
        )
        for t in autotexts: t.set_fontsize(12)
        fig.tight_layout()
        st.pyplot(fig)

    r2c1, r2c2 = st.columns(2)

    # Age Distribution
    with r2c1:
        st.markdown('<p class="section-header">Age Distribution</p>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(5.5, 3.8))
        ax.hist(fdf["Age"], bins=12, color="#6366f1", edgecolor="white", alpha=0.85)
        ax.set_xlabel("Age"); ax.set_ylabel("Count")
        # KDE overlay
        from scipy.stats import gaussian_kde
        kde_x = np.linspace(fdf["Age"].min(), fdf["Age"].max(), 200)
        kde = gaussian_kde(fdf["Age"])
        ax2 = ax.twinx()
        ax2.plot(kde_x, kde(kde_x), color="#f59e0b", linewidth=2.5)
        ax2.set_yticks([])
        ax2.spines["top"].set_visible(False)
        ax2.spines["right"].set_visible(False)
        fig_style(ax)
        fig.tight_layout()
        st.pyplot(fig)

    # Age by Disease — Boxplot
    with r2c2:
        st.markdown('<p class="section-header">Age Spread by Disease</p>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(5.5, 3.8))
        order = fdf.groupby("Disease")["Age"].median().sort_values().index
        sns.boxplot(data=fdf, x="Disease", y="Age", order=order,
                    palette=PAL, ax=ax, linewidth=1.2,
                    flierprops=dict(marker="o", markersize=4, alpha=0.6))
        ax.set_xlabel("Disease"); ax.set_ylabel("Age")
        fig_style(ax)
        plt.xticks(rotation=15)
        fig.tight_layout()
        st.pyplot(fig)

# ══════════════════════════════════════════════
# TAB 2 — DRUG & EFFECTIVENESS
# ══════════════════════════════════════════════
with tab2:
    r1c1, r1c2 = st.columns(2)

    # Drug Usage
    with r1c1:
        st.markdown('<p class="section-header">Drug Usage Count</p>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(5.5, 3.8))
        dc = fdf["Drug"].value_counts()
        sns.barplot(x=dc.index, y=dc.values, palette=PAL, ax=ax)
        ax.set_xlabel("Drug"); ax.set_ylabel("Count")
        plt.xticks(rotation=20)
        fig_style(ax)
        fig.tight_layout()
        st.pyplot(fig)

    # Effectiveness Distribution
    with r1c2:
        st.markdown('<p class="section-header">Drug Effectiveness Levels</p>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(5.5, 3.8))
        eff_order = ["Average", "Good", "Excellent"]
        ec = fdf["Effectiveness"].value_counts().reindex(eff_order)
        colors_eff = ["#f59e0b","#10b981","#6366f1"]
        bars = ax.bar(ec.index, ec.values, color=colors_eff, edgecolor="white", width=0.5)
        for bar in bars:
            ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.3,
                    str(int(bar.get_height())), ha="center", fontsize=11, fontweight="bold")
        ax.set_ylabel("Count")
        fig_style(ax)
        fig.tight_layout()
        st.pyplot(fig)

    r2c1, r2c2 = st.columns(2)

    # Effectiveness by Gender — grouped bar
    with r2c1:
        st.markdown('<p class="section-header">Effectiveness by Gender</p>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(5.5, 3.8))
        eff_gender = fdf.groupby(["Effectiveness","Gender"]).size().unstack(fill_value=0)
        eff_gender = eff_gender.reindex(["Average","Good","Excellent"])
        eff_gender.plot(kind="bar", ax=ax, color=["#6366f1","#ec4899"],
                        edgecolor="white", width=0.6)
        ax.set_xlabel("Effectiveness"); ax.set_ylabel("Count")
        ax.legend(title="Gender", fontsize=9)
        plt.xticks(rotation=0)
        fig_style(ax)
        fig.tight_layout()
        st.pyplot(fig)

    # Side Effects Donut
    with r2c2:
        st.markdown('<p class="section-header">Side Effects Profile</p>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(5.5, 3.8))
        se = fdf["SideEffects"].value_counts()
        wedges, texts, autotexts = ax.pie(
            se, labels=se.index, autopct="%1.1f%%",
            colors=["#10b981","#f59e0b","#ef4444"],
            startangle=90, wedgeprops=dict(width=0.55, edgecolor="white", linewidth=2)
        )
        for t in autotexts: t.set_fontsize(12)
        ax.set_title("Low / Medium / High", fontsize=11)
        fig.tight_layout()
        st.pyplot(fig)

    # Drug × Disease Heatmap
    st.markdown('<p class="section-header">Drug Usage Heatmap (Disease vs Drug)</p>', unsafe_allow_html=True)
    fig, ax = plt.subplots(figsize=(10, 3.5))
    hm = fdf.groupby(["Disease","Drug"]).size().unstack(fill_value=0)
    sns.heatmap(hm, annot=True, fmt="d", cmap="YlOrRd", linewidths=0.5,
                linecolor="#f0f0f0", ax=ax, cbar_kws={"shrink":0.7})
    ax.set_xlabel("Drug"); ax.set_ylabel("Disease")
    fig_style(ax)
    fig.tight_layout()
    st.pyplot(fig)

# ══════════════════════════════════════════════
# TAB 3 — CLINICAL METRICS
# ══════════════════════════════════════════════
with tab3:
    r1c1, r1c2 = st.columns(2)

    # Dosage vs Recovery Rate
    with r1c1:
        st.markdown('<p class="section-header">Dosage vs Recovery Rate</p>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(5.5, 3.8))
        drug_colors = {d: PAL[i] for i, d in enumerate(fdf["Drug"].unique())}
        for drug, group in fdf.groupby("Drug"):
            ax.scatter(group["Dosage_mg"], group["Recovery_Rate"],
                       color=drug_colors[drug], label=drug, alpha=0.75, s=60, edgecolors="white", linewidth=0.5)
        ax.set_xlabel("Dosage (mg)"); ax.set_ylabel("Recovery Rate (%)")
        ax.legend(fontsize=8, title="Drug")
        fig_style(ax)
        fig.tight_layout()
        st.pyplot(fig)

    # Cost by Drug — violin
    with r1c2:
        st.markdown('<p class="section-header">Cost Distribution by Drug</p>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(5.5, 3.8))
        sns.violinplot(data=fdf, x="Drug", y="Cost_INR", palette=PAL, ax=ax,
                       inner="quartile", linewidth=1)
        ax.set_xlabel("Drug"); ax.set_ylabel("Cost (₹)")
        plt.xticks(rotation=20)
        fig_style(ax)
        fig.tight_layout()
        st.pyplot(fig)

    r2c1, r2c2 = st.columns(2)

    # Treatment Duration by Disease
    with r2c1:
        st.markdown('<p class="section-header">Treatment Duration by Disease</p>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(5.5, 3.8))
        sns.boxplot(data=fdf, x="Disease", y="Duration_days", palette=PAL, ax=ax,
                    linewidth=1.2, flierprops=dict(marker="o", markersize=4))
        ax.set_xlabel("Disease"); ax.set_ylabel("Duration (days)")
        plt.xticks(rotation=15)
        fig_style(ax)
        fig.tight_layout()
        st.pyplot(fig)

    # Blood Pressure Distribution
    with r2c2:
        st.markdown('<p class="section-header">Blood Pressure by Gender</p>', unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(5.5, 3.8))
        for i, (gender, group) in enumerate(fdf.groupby("Gender")):
            ax.hist(group["BloodPressure"], bins=10, alpha=0.65,
                    color=["#6366f1","#ec4899"][i], label=gender, edgecolor="white")
        ax.set_xlabel("Blood Pressure (mmHg)"); ax.set_ylabel("Count")
        ax.legend(fontsize=9)
        fig_style(ax)
        fig.tight_layout()
        st.pyplot(fig)

    # Correlation Heatmap
    st.markdown('<p class="section-header">Numeric Feature Correlation Heatmap</p>', unsafe_allow_html=True)
    fig, ax = plt.subplots(figsize=(10, 4))
    num_cols = ["Age","Dosage_mg","Duration_days","Cost_INR","Recovery_Rate","BloodPressure","Cholesterol"]
    corr = fdf[num_cols].corr()
    mask = np.triu(np.ones_like(corr, dtype=bool))
    sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="coolwarm",
                center=0, linewidths=0.5, ax=ax, cbar_kws={"shrink":0.8},
                annot_kws={"size":10})
    fig_style(ax)
    fig.tight_layout()
    st.pyplot(fig)

    # Recovery Rate by Drug — strip + box combined
    st.markdown('<p class="section-header">Recovery Rate by Drug</p>', unsafe_allow_html=True)
    fig, ax = plt.subplots(figsize=(10, 4))
    sns.boxplot(data=fdf, x="Drug", y="Recovery_Rate", palette=PAL, ax=ax,
                width=0.4, linewidth=1.2, fliersize=0)
    sns.stripplot(data=fdf, x="Drug", y="Recovery_Rate", color="#1e293b",
                  size=4, alpha=0.45, jitter=True, ax=ax)
    ax.set_xlabel("Drug"); ax.set_ylabel("Recovery Rate (%)")
    fig_style(ax)
    fig.tight_layout()
    st.pyplot(fig)

# ══════════════════════════════════════════════
# TAB 4 — DATA TABLE
# ══════════════════════════════════════════════
with tab4:
    st.markdown('<p class="section-header">Patient Dataset</p>', unsafe_allow_html=True)

    col_a, col_b = st.columns([3, 1])
    with col_a:
        search = st.text_input("🔎 Search by Drug or Disease", "")
    with col_b:
        st.markdown("<br>", unsafe_allow_html=True)

    display_df = fdf.copy()
    if search:
        mask = (
            display_df["Drug"].str.contains(search, case=False) |
            display_df["Disease"].str.contains(search, case=False)
        )
        display_df = display_df[mask]

    st.dataframe(display_df.reset_index(drop=True), use_container_width=True, height=420)

    # Summary stats
    st.markdown('<p class="section-header" style="margin-top:16px">Summary Statistics</p>', unsafe_allow_html=True)
    st.dataframe(
        fdf[["Age","Dosage_mg","Duration_days","Cost_INR","Recovery_Rate","BloodPressure","Cholesterol"]]
        .describe().round(2),
        use_container_width=True
    )

    # Download button
    csv = fdf.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download Filtered Data as CSV", csv, "drug_analysis.csv", "text/csv")

# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.markdown("---")
st.markdown("📘 **DADV Mini Project — Drug Analysis Dashboard** | Built with Streamlit & Seaborn")