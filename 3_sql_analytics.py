import sqlite3
import pandas as pd

# Connexion à notre base SQLite
conn = sqlite3.connect('dakar_immo.db')

print("🔍 Exécution des requêtes SQL avancées et certification des données...\n")

# 1. CRÉATION DE LA VUE FINALE CERTIFIÉE
# - Dédoublonnage métier (ignore les URLs différentes pour une même annonce republiée)
# - Reclassification des faux mensuels
# - Gestion explicite des NULL (NaN) sur nb_pieces
query_export_pbi = """
WITH Base_Dedoublonnee AS (
    SELECT 
        titre_brut,
        CASE 
            WHEN type_offre = 'Location Mensuelle' AND nb_pieces >= 2 AND prix_fcfa <= 120000 
            THEN 'Location Journalière / Meublé'
            ELSE type_offre 
        END as type_offre,
        CASE 
            WHEN quartier IN ('Sacré-Coeur', 'Mermoz') THEN 'Mermoz-Sacré Coeur'
            ELSE quartier
        END as quartier,
        nb_pieces,
        prix_fcfa,
        MIN(url) as url -- Garde 1 seule URL si un courtier a spammé la même annonce
    FROM annonces_immo
    GROUP BY titre_brut, type_offre, quartier, nb_pieces, prix_fcfa
),
Stats_Secteur AS (
    SELECT 
        *,
        CASE 
            WHEN nb_pieces IS NOT NULL 
            THEN ROUND(AVG(prix_fcfa) OVER (PARTITION BY quartier, nb_pieces, type_offre), 0)
            ELSE ROUND(AVG(prix_fcfa) OVER (PARTITION BY quartier, type_offre), 0)
        END as prix_moyen_comparables,
        COUNT(*) OVER (PARTITION BY quartier, nb_pieces, type_offre) as total_comparables_exacts
    FROM Base_Dedoublonnee
    WHERE (type_offre = 'Location Mensuelle' AND prix_fcfa BETWEEN 75000 AND 3500000)
       OR (type_offre = 'Location Journalière / Meublé' AND prix_fcfa BETWEEN 15000 AND 250000)
       OR (type_offre = 'Vente' AND prix_fcfa >= 10000000)
)
SELECT 
    titre_brut,
    type_offre,
    quartier,
    COALESCE(CAST(CAST(nb_pieces AS INT) AS TEXT) || ' pièces', 'Non précisé') as categorie_pieces,
    nb_pieces,
    prix_fcfa,
    prix_moyen_comparables,
    ROUND(((prix_moyen_comparables - prix_fcfa) * 100.0 / prix_moyen_comparables), 1) as reduction_pct,
    CASE 
        WHEN nb_pieces IS NULL THEN '❓ Taille non précisée'
        WHEN prix_fcfa <= (prix_moyen_comparables * 0.80) AND total_comparables_exacts >= 3 THEN '🔥 Pépite (-20% et plus)'
        WHEN prix_fcfa < (prix_moyen_comparables * 0.95) THEN '✅ Bon Prix'
        WHEN prix_fcfa <= (prix_moyen_comparables * 1.10) THEN '⚖️ Prix du Marché'
        ELSE '⚠️ Au-dessus du marché'
    END as statut_opportunite,
    url
FROM Stats_Secteur;
"""

# Sauvegarde dans SQLite et export CSV pour Power BI
df_pbi = pd.read_sql_query(query_export_pbi, conn)
df_pbi.to_sql('vue_powerbi_immo', conn, if_exists='replace', index=False)
df_pbi.to_csv('data_powerbi_ready.csv', index=False, encoding='utf-8-sig')

# 2. VÉRIFICATION DU TOP DES QUARTIERS
query_quartiers = """
SELECT 
    quartier,
    COUNT(*) as volume_annonces,
    ROUND(AVG(prix_fcfa), 0) as loyer_moyen_fcfa,
    MIN(prix_fcfa) as loyer_min_fcfa,
    MAX(prix_fcfa) as loyer_max_fcfa
FROM vue_powerbi_immo
WHERE type_offre = 'Location Mensuelle'
GROUP BY quartier
HAVING COUNT(*) >= 5
ORDER BY loyer_moyen_fcfa DESC
LIMIT 15;
"""
df_quartiers = pd.read_sql_query(query_quartiers, conn)
print("🏆 TOP DES QUARTIERS CERTIFIÉS PAR LOYER MOYEN (Min. 5 annonces) :")
print(df_quartiers.to_string(index=False))
print("-" * 70)

# 3. VÉRIFICATION DES VRAIES PÉPITES (Zéro NaN, Zéro doublon courtier !)
query_pepites = """
SELECT 
    quartier,
    categorie_pieces,
    prix_fcfa as loyer_annonce,
    prix_moyen_comparables as loyer_moyen_secteur,
    reduction_pct
FROM vue_powerbi_immo
WHERE type_offre = 'Location Mensuelle'
  AND statut_opportunite = '🔥 Pépite (-20% et plus)'
ORDER BY reduction_pct DESC;
"""
df_pepites = pd.read_sql_query(query_pepites, conn)
print(f"\n💎 DÉTECTEUR DE PÉPITES CERTIFIÉ : {len(df_pepites)} vraies 'Bonnes Affaires' identifiées !")
print(df_pepites.head(10).to_string(index=False))

print(f"\n🚀 Préparation Power BI terminée : {len(df_pbi)} annonces uniques exportées dans 'data_powerbi_ready.csv' !")

conn.close()