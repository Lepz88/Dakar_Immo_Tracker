import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# 1. Configuration de la page
st.set_page_config(
    page_title="Dakar Immo Tracker",
    page_icon="🏙️",
    layout="wide"
)

# Style CSS pour reproduire le bandeau sombre et les cartes de votre Power BI
st.markdown("""
    <style>
    .main-header {
        background-color: #1E293B;
        padding: 18px 25px;
        border-radius: 8px;
        color: white;
        margin-bottom: 20px;
    }
    .main-header h1 { color: white; margin: 0; font-size: 26px; }
    .main-header p { color: #94A3B8; margin: 5px 0 0 0; font-size: 14px; font-style: italic; }
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        padding: 15px 20px;
        border-radius: 10px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.04);
    }
    </style>
    <div class="main-header">
        <h1>🏙️ DAKAR IMMO TRACKER — Observatoire & Détecteur d'Opportunités</h1>
        <p>Pipeline End-to-End (Web Scraping Python • SQL • Power BI / Streamlit) | 968 Annonces Uniques Certifiées</p>
    </div>
""", unsafe_allow_html=True)

# 2. Chargement intelligent des données
@st.cache_data
def load_data():
    base_dir = Path(__file__).resolve().parent
    posibles = [
        base_dir / "data" / "processed" / "data_powerbi_ready.csv",
        base_dir / "data_powerbi_ready.csv",
         *base_dir.rglob("data_powerbi_ready.csv")
    ]
    for path in posibles:
        if path.exists():
            return pd.read_csv(path)
    st.error("❌ Fichier `data_powerbi_ready.csv` introuvable dans le projet.")
    st.stop()

df = load_data()

# Détection automatique de la colonne titre/description
col_titre = next((c for c in ["titre", "titre_brut", "description", "Description de l'Annonce"] if c in df.columns), df.columns[0])

# 3. Barre latérale de filtres (Colonne de gauche)
st.sidebar.header("🎯 Filtres du Marché")

types_offre = sorted(df["type_offre"].dropna().unique().tolist())
default_idx = types_offre.index("Location Mensuelle") if "Location Mensuelle" in types_offre else 0
selected_offre = st.sidebar.radio("Type d'Offre", types_offre, index=default_idx)

df_filtered = df[df["type_offre"] == selected_offre].copy()

quartiers = ["Tous"] + sorted(df_filtered["quartier"].dropna().unique().tolist())
selected_quartier = st.sidebar.selectbox("Quartier", quartiers)
if selected_quartier != "Tous":
    df_filtered = df_filtered[df_filtered["quartier"] == selected_quartier]

pieces_dispo = sorted([int(x) for x in df_filtered["nb_pieces"].dropna().unique()])
pieces = ["Toutes"] + pieces_dispo
selected_pieces = st.sidebar.selectbox("Nombre de Pièces", pieces)
if selected_pieces != "Toutes":
    df_filtered = df_filtered[df_filtered["nb_pieces"] == selected_pieces]

# 4. Les 4 Cartes KPI en haut
col1, col2, col3, col4 = st.columns(4)
total_annonces = len(df_filtered)
prix_moyen = int(round(df_filtered["prix_fcfa"].mean())) if total_annonces > 0 else 0
prix_median = int(round(df_filtered["prix_fcfa"].median())) if total_annonces > 0 else 0
nb_bonnes_affaires = len(df_filtered[df_filtered["statut_opportunite"].astype(str).str.contains("Bon Prix", case=False, na=False)])

col1.metric("Total Annonces", f"{total_annonces:,}".replace(",", " "))
col2.metric("Prix Moyen (FCFA)", f"{prix_moyen:,}".replace(",", " "))
col3.metric("Prix Médian (FCFA)", f"{prix_median:,}".replace(",", " "))
col4.metric("Nb Bonnes Affaires", f"{nb_bonnes_affaires:,}".replace(",", " "))

st.write("")

# 5. Les 2 Graphiques du milieu
c_left, c_right = st.columns([3, 2])

with c_left:
    st.subheader("🏆 Top 10 des Quartiers par Prix Médian (FCFA)")
    top_q = (
        df_filtered.groupby("quartier")["prix_fcfa"]
        .median()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )
    fig_q = px.bar(
        top_q.sort_values("prix_fcfa", ascending=True),
        x="prix_fcfa", y="quartier", orientation="h",
        text_auto=".2s", color_discrete_sequence=["#2563EB"]
    )
    fig_q.update_layout(
        xaxis_title="Prix Médian (FCFA)",
        yaxis_title="",
        height=380,
        margin=dict(l=10, r=20, t=10, b=10)
    )
    st.plotly_chart(fig_q, use_container_width=True)

with c_right:
    st.subheader("🏢 Prix Médian selon le Nombre de Pièces")
    df_p = (
        df_filtered[df_filtered["nb_pieces"].between(1, 6)]
        .groupby("nb_pieces")["prix_fcfa"]
        .median()
        .reset_index()
    )
    fig_p = px.bar(
        df_p, x="nb_pieces", y="prix_fcfa",
        text_auto=".2s", color_discrete_sequence=["#2563EB"]
    )
    fig_p.update_layout(
        xaxis=dict(tickmode="linear"),
        xaxis_title="Nombre de Pièces",
        yaxis_title="Prix Médian (FCFA)",
        height=380,
        margin=dict(l=10, r=20, t=10, b=10)
    )
    st.plotly_chart(fig_p, use_container_width=True)

# 6. Le Détecteur d'Opportunités en bas
st.subheader("💎 Détecteur d'Opportunités — Top Annonces Sous-Cotées (Bon Prix)")

# Détection automatique de la colonne "prix du marché"
col_marche = next(
    (c for c in df.columns if any(k in c.lower() for k in ["moyen", "median", "marche", "comparatif", "ref"]) and c != "prix_fcfa"),
    None
)

colonnes_souhaitees = ["quartier", "nb_pieces", "prix_fcfa"]
if col_marche:
    colonnes_souhaitees.append(col_marche)
colonnes_souhaitees += ["reduction_pct", "url", col_titre]

# On ne garde que les colonnes qui existent vraiment dans le CSV
colonnes_finales = [c for c in colonnes_souhaitees if c in df_filtered.columns]

df_deals = (
    df_filtered[df_filtered["statut_opportunite"].astype(str).str.contains("Bon Prix", case=False, na=False)]
    .sort_values(by="reduction_pct", ascending=False)
    [colonnes_finales]
)

config_colonnes = {
    "quartier": "Quartier",
    "nb_pieces": st.column_config.NumberColumn("Pièces", format="%d"),
    "prix_fcfa": st.column_config.NumberColumn("Loyer Affiché (FCFA)", format="%d"),
    "reduction_pct": st.column_config.ProgressColumn("Gain (%)", format="%.2f%%", min_value=0, max_value=100),
    "url": st.column_config.LinkColumn("Annonce", display_text="🔗 Ouvrir"),
    col_titre: "Description de l'Annonce"
}
if col_marche:
    config_colonnes[col_marche] = st.column_config.NumberColumn("Prix Marché (FCFA)", format="%d")

st.dataframe(
    df_deals,
    use_container_width=True,
    hide_index=True,
    column_config=config_colonnes
)