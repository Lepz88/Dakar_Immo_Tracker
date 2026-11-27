import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random

# En-tête pour simuler un vrai navigateur (évite d'être bloqué)
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
}

# URL de CoinAfrique Sénégal - Location d'appartements
BASE_URL = "https://sn.coinafrique.com/categorie/appartements?page="

def scrape_coinafrique(nb_pages=20):
    annonces = []
    
    print(f"🚀 Démarrage du scraping sur {nb_pages} pages...")
    
    for page in range(1, nb_pages + 1):
        url = f"{BASE_URL}{page}"
        response = requests.get(url, headers=HEADERS)
        
        if response.status_code != 200:
            print(f"⚠️ Erreur sur la page {page} (Statut {response.status_code})")
            continue
            
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Sélection des blocs d'annonces (les classes CSS de CoinAfrique)
        cards = soup.find_all('div', class_='col s6 m4 l3')
        
        for card in cards:
            try:
                # Extraction brute des textes (c'est normal si c'est "sale", on nettoiera à l'étape 2 !)
                prix = card.find('p', class_='ad__card-price').text.strip() if card.find('p', class_='ad__card-price') else None
                titre = card.find('p', class_='ad__card-description').text.strip() if card.find('p', class_='ad__card-description') else None
                adresse = card.find('p', class_='ad__card-location').text.replace('location_on', '').strip() if card.find('p', class_='ad__card-location') else None
                lien = "https://sn.coinafrique.com" + card.find('a', class_='card-image')['href'] if card.find('a', class_='card-image') else None
                
                annonces.append({
                    'titre_brut': titre,
                    'prix_brut': prix,
                    'localisation_brute': adresse,
                    'url': lien
                })
            except Exception as e:
                continue
                
        print(f"✅ Page {page}/{nb_pages} extraite ({len(annonces)} annonces au total)")
        
        # Pause aléatoire entre 1 et 2 secondes pour respecter le serveur
        time.sleep(random.uniform(1, 2))
        
    # Sauvegarde des données BRUTES (Raw Data)
    df_brut = pd.DataFrame(annonces)
    df_brut.to_csv('data_immo_brut.csv', index=False, encoding='utf-8-sig')
    print(f"\n🎉 Terminé ! {len(df_brut)} annonces sauvegardées dans 'data_immo_brut.csv'.")

if __name__ == "__main__":
    # On commence par 20 pages (~1600 annonces), vous pourrez augmenter à 30 ou 50 si tout marche bien !
    scrape_coinafrique(nb_pages=20)