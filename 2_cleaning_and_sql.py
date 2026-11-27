import pandas as pd
import re
import sqlite3

print("🧹 Démarrage du nettoyage des données (Data Cleaning)...")

# 1. Chargement des données brutes
df = pd.read_csv('data_immo_brut.csv')
nb_initial = len(df)

# 2. Suppression des doublons exacts (basé sur l'URL de l'annonce)
df = df.drop_duplicates(subset=['url']).copy()

# 3. Nettoyage du Prix (Transformer "450 000CFA" en entier 450000)
def clean_price(val):
    if pd.isna(val) or "demande" in str(val).lower():
        return None
    # On garde uniquement les chiffres via Regex
    chiffres = re.sub(r'[^\d]', '', str(val))
    return int(chiffres) if chiffres else None

df['prix_fcfa'] = df['prix_brut'].apply(clean_price)

# On écarte les annonces sans prix affiché pour l'analyse statistique
df = df.dropna(subset=['prix_fcfa']).copy()
df['prix_fcfa'] = df['prix_fcfa'].astype('int64')

# 4. Nettoyage de la Localisation ("Ouest Foire, Dakar, Sénégal" -> Quartier: "Ouest Foire")
def extract_quartier(loc):
    if pd.isna(loc):
        return "Non précisé"
    parts = str(loc).split(',')
    return parts[0].strip()

df['quartier'] = df['localisation_brute'].apply(extract_quartier)

# On s'assure de ne garder que la région de Dakar
df = df[df['localisation_brute'].str.contains('Dakar', case=False, na=False)].copy()

# 5. Extraction du Nombre de Pièces via Regex (ex: "4 pièces", "F3", "Studio")
def extract_pieces(titre):
    titre_low = str(titre).lower()
    # Cherche "X pieces" ou "X pièces" ou "fX" ou "X chambres"
    match = re.search(r'(\d+)\s*(?:pi[eè]ces?|chambres?)|f(\d+)', titre_low)
    if match:
        nb = match.group(1) if match.group(1) else match.group(2)
        return int(nb)
    elif 'studio' in titre_low:
        return 1
    return None

df['nb_pieces'] = df['titre_brut'].apply(extract_pieces)

# 6. RÈGLE MÉTIER (Business Logic) : Catégoriser l'offre (Location Mensuelle vs Journalière vs Vente)
def categorize_offer(row):
    titre = str(row['titre_brut']).lower()
    prix = row['prix_fcfa']
    
    if 'vente' in titre or 'vendre' in titre or prix >= 5000000:
        return 'Vente'
    elif 'meubl' in titre or 'jour' in titre or 'nuit' in titre or prix < 75000:
        return 'Location Journalière / Meublé'
    else:
        return 'Location Mensuelle'

df['type_offre'] = df.apply(categorize_offer, axis=1)

# 7. Sélection des colonnes propres
colonnes_finales = ['titre_brut', 'type_offre', 'quartier', 'nb_pieces', 'prix_fcfa', 'url']
df_clean = df[colonnes_finales]

# 8. CHARGEMENT DANS LA BASE DE DONNÉES SQL (SQLite)
conn = sqlite3.connect('dakar_immo.db')
df_clean.to_sql('annonces_immo', conn, if_exists='replace', index=False)

print(f"✅ Nettoyage terminé ! {nb_initial} annonces brutes -> {len(df_clean)} annonces propres et exploitables.")
print("💾 Base de données SQL 'dakar_immo.db' créée avec succès (Table: annonces_immo).\n")

# --- ÉTAPE BONUS : Vérification par une vraie requête SQL d'analyse ---
print("📊 APERÇU SQL : Répartition des annonces par type d'offre :")
query_check = """
SELECT 
    type_offre, 
    COUNT(*) as nombre_annonces,
    ROUND(AVG(prix_fcfa), 0) as prix_moyen_fcfa,
    MIN(prix_fcfa) as prix_min,
    MAX(prix_fcfa) as prix_max
FROM annonces_immo
GROUP BY type_offre;
"""
df_sql_check = pd.read_sql_query(query_check, conn)
print(df_sql_check.to_string(index=False))

conn.close()