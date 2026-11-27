# 🏠 Dakar Immo Tracker — Analyse du Marché Immobilier & Détecteur de « Pépites »

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)]https://dakar-immo-tracker.streamlit.app/
![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-ETL%20%26%20Cleaning-150458?logo=pandas&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-Window%20Functions-orange)
![Plotly](https://img.shields.io/badge/Plotly-Dataviz-3F4F75?logo=plotly&logoColor=white)

## 🌐 Dashboard Interactif (Streamlit)
*Cliquez sur l'image ci-dessous pour tester l'application en direct :*


[![Aperçu Streamlit](streamlit_preview.png)]https://dakar-immo-tracker.streamlit.app/

## 📊 Version Power BI Desktop
*Aperçu du rapport réalisé sur Power BI (avec thème personnalisé JSON) :*

![Aperçu Power BI](powerbi_preview.png)

> **💡 En 7 secondes :** Application web interactive analysant **968 annonces immobilières** réparties sur **29 quartiers de Dakar**, intégrant un algorithme SQL qui a permis d'identifier **224 « Bonnes Affaires »** sous-évaluées par rapport au prix de leur secteur.  
> 👉 **[Tester le Dashboard en direct]https://dakar-immo-tracker.streamlit.app/**

---

## 1. 🎯 Le Problème (Contexte Métier)
À Dakar, le marché immobilier est en forte croissance mais souffre d'un manque critique de transparence :
* **Opacité des prix :** Aucun référentiel public centralisé ne permet d'évaluer rapidement si un loyer ou un prix de vente est cohérent avec son quartier.
* **Données brutes bruitées :** Les plateformes d'annonces mélangent locations journalières, mensuelles et ventes, tout en contenant des doublons et des prix aberrants (outliers) qui faussent les moyennes.
* **Objectif :** Transformer des annonces brutes en un outil d'aide à la décision permettant à un investisseur, une agence ou un locataire d'identifier le **juste prix** et les meilleures opportunités en moins de 30 secondes.

---

## 2. 📊 Les Données (Action + Contexte + Impact)
À partir d'annonces immobilières collectées sur le marché dakarois (CoinAfrique Sénégal), un pipeline de fiabilisation a produit un dataset propre et exploitable (`data_powerbi_ready.csv`) :
* **Volume qualifié :** **968 annonces** nettoyées et structurées sur **29 quartiers** de Dakar (Almadies, Fann, Dakar Plateau, Mermoz-Sacré Cœur, Yoff, Ouest Foire, etc.).
* **Enrichissement métier (10 variables clés) :** `type_offre`, `quartier`, `categorie_pieces`, `nb_pieces`, `prix_fcfa`, `prix_moyen_comparables`, `reduction_pct`, `statut_opportunite`, `titre_brut`, `url`.
* **Fiabilisation :** Séparation stricte des types d'offres (Location Mensuelle, Location Journalière / Meublé, Vente), suppression des anomalies de saisie et standardisation des catégories de pièces.

---

## 3. 🛠️ La Méthode (Pipeline End-to-End)
1. **Nettoyage & Feature Engineering (Python / Pandas) :** Normalisation des prix en FCFA, extraction du nombre de pièces, traitement des valeurs manquantes et filtrage des outliers.
2. **Détecteur de Pépites (SQL — Window Functions) :** Calcul dynamique du prix moyen comparable par `quartier` et `categorie_pieces` (`AVG() OVER (PARTITION BY ...)`) afin de mesurer l'écart en pourcentage (`reduction_pct`) et qualifier automatiquement chaque annonce (`statut_opportunite`).
3. **Visualisation & Déploiement (Plotly & Streamlit) :** Conception d'un tableau de bord interactif avec filtres dynamiques (quartier, type d'offre, budget, opportunités) déployé en ligne pour un accès immédiat sans installation.

---

## 4. 📈 Les Résultats & Valeur Ajoutée
* **224 « Bonnes Affaires » certifiées :** L'algorithme SQL a isolé automatiquement les biens nettement en dessous du marché comparable (ex. : un 4 pièces à **Fann** à 500 000 FCFA contre 1,67M FCFA en moyenne dans le secteur, soit **-70,1%** ; un 4 pièces à **Dakar Plateau** à 400 000 FCFA contre 1,27M FCFA, soit **-68,5%**).
* **Cartographie claire des écarts de prix :** Mise en évidence précise de la segmentation entre les zones premium (Fann, Dakar Plateau, Almadies) et les options plus accessibles (ex. : 1 pièce à **Yoff** autour de 237 000 FCFA en moyenne, avec des opportunités dès 80 000 FCFA).
* **Gain de temps opérationnel :** Réduction du temps de veille immobilière comparative de plusieurs heures de recherche manuelle à **quelques clics** avec lien direct vers chaque annonce.

---

## 🚀 Exécuter le projet en local

```bash
# 1. Cloner le dépôt
git clone https://github.com/Lepz88/Dakar_Immo_Tracker.git
cd Dakar_Immo_Tracker

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Lancer l'application Streamlit
streamlit run app.py