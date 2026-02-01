"""
Module SEO Score - Calcul du score de maturite SEO d'un site web.

Ce module effectue un audit SEO technique en evaluant 10 criteres essentiels
pour le referencement naturel. Il fournit un score detaille avec des
recommandations d'amelioration.

Usage:
    from seo_tools.seo_score import audit_seo

    score, details = audit_seo("https://example.com")
    print(f"Score: {score}/10")
    for detail in details:
        print(detail)
"""

import logging
import re
import requests
from bs4 import BeautifulSoup
from .config import config
from .utils import handle_request_exception, truncate_text

# Configuration du logger pour ce module
logger = logging.getLogger('seo_tools.seo_score')


def audit_seo(url, timeout=None):
    """
    Calcule le score SEO d'un site web sur 10 criteres techniques.

    Criteres evalues :
    1. Balise <title> presente et remplie
    2. Meta description presente et de bonne longueur
    3. Balise <h1> presente et unique
    4. Balises Open Graph (OG) pour les reseaux sociaux
    5. Meta viewport (responsive design)
    6. Attribut alt sur les images
    7. Balise canonical (URL canonique)
    8. Meta robots (indexation)
    9. Protocole HTTPS
    10. Temps de chargement acceptable

    Args:
        url (str): URL du site a auditer
        timeout (int, optional): Timeout de la requete en secondes.
                                 Si None, utilise la valeur par defaut de config

    Returns:
        tuple: (score, details)
            - score (int): Score SEO sur 10
            - details (list): Liste des messages de diagnostic pour chaque critere

    Examples:
        >>> score, details = audit_seo("https://example.com")
        >>> print(f"Score: {score}/10")
        Score: 8/10
        >>> for detail in details:
        ...     print(detail)
        [OK] Title: Example Domain
        [OK] Meta description (43 caracteres)
        [WARN] H1 manquant
        ...

    Note:
        En cas d'erreur de connexion, retourne (0, [message_erreur])
    """
    # Utilisation du timeout par defaut si non specifie
    if timeout is None:
        timeout = config.DEFAULT_TIMEOUT

    logger.info(f"Audit SEO de: {url}")

    # Initialisation
    score = 0
    details = []

    try:
        # Mesure du temps de reponse
        import time
        start_time = time.time()

        # Requete HTTP avec headers professionnels
        response = requests.get(
            url,
            headers=config.HTTP_HEADERS,
            timeout=timeout,
            allow_redirects=True
        )

        response_time = time.time() - start_time

        # Verification du status HTTP
        response.raise_for_status()

        # Parsing HTML - forcer l'encodage UTF-8 pour eviter les problemes de decodage
        response.encoding = response.apparent_encoding or 'utf-8'
        soup = BeautifulSoup(response.text, 'html.parser')

        # === Critere 1 : Balise Title ===
        title_tag = soup.find('title')
        # Normaliser les espaces AVANT la verification (remplacer espaces multiples et retours a la ligne par un seul espace)
        title_text = re.sub(r'\s+', ' ', title_tag.text).strip() if title_tag and title_tag.text else ""
        if title_text:
            title_length = len(title_text)

            if 30 <= title_length <= 60:
                score += 1
                details.append(f"[OK] Title ({title_length} car): {truncate_text(title_text, 50)}")
            elif title_length < 30:
                score += 0.5
                details.append(f"[WARN] Title trop court ({title_length} car): {truncate_text(title_text, 50)}")
            else:
                score += 0.5
                details.append(f"[WARN] Title trop long ({title_length} car): {truncate_text(title_text, 50)}")
        else:
            details.append("[KO] Aucune balise <title>")

        # === Critere 2 : Meta Description ===
        meta_desc = soup.find("meta", attrs={'name': 'description'})
        desc_text = re.sub(r'\s+', ' ', meta_desc.get('content', '')).strip() if meta_desc else ""
        if desc_text:
            desc_length = len(desc_text)

            if 120 <= desc_length <= 160:
                score += 1
                details.append(f"[OK] Meta description ({desc_length} car): {truncate_text(desc_text, 50)}")
            elif desc_length < 120:
                score += 0.5
                details.append(f"[WARN] Meta description courte ({desc_length} car)")
            else:
                score += 0.5
                details.append(f"[WARN] Meta description longue ({desc_length} car)")
        else:
            details.append("[KO] Aucune meta description")

        # === Critere 3 : Balise H1 ===
        h1_tags = soup.find_all('h1')
        if len(h1_tags) == 1:
            # Normaliser les espaces dans le H1
            h1_text = re.sub(r'\s+', ' ', h1_tags[0].text).strip()
            score += 1
            details.append(f"[OK] H1 unique: {truncate_text(h1_text, 50)}")
        elif len(h1_tags) > 1:
            score += 0.5
            details.append(f"[WARN] Plusieurs H1 ({len(h1_tags)} trouves)")
        else:
            details.append("[KO] Aucun H1")

        # === Critere 4 : Open Graph ===
        og_tags = soup.find_all('meta', property=lambda x: x and x.startswith('og:'))
        if len(og_tags) >= 3:
            score += 1
            details.append(f"[OK] Open Graph ({len(og_tags)} balises)")
        elif len(og_tags) > 0:
            score += 0.5
            details.append(f"[WARN] Open Graph incomplet ({len(og_tags)} balises)")
        else:
            details.append("[KO] Aucune balise Open Graph")

        # === Critere 5 : Responsive (Viewport) ===
        viewport = soup.find('meta', attrs={'name': 'viewport'})
        if viewport:
            score += 1
            details.append("[OK] Viewport (responsive)")
        else:
            details.append("[KO] Pas de viewport (non responsive)")

        # === Critere 6 : Attributs Alt sur les images ===
        images = soup.find_all('img')
        if images:
            images_with_alt = sum(1 for img in images if img.get('alt') is not None)
            alt_ratio = (images_with_alt / len(images)) * 100

            if alt_ratio == 100:
                score += 1
                details.append(f"[OK] Alt images (100%, {len(images)} images)")
            elif alt_ratio >= 50:
                score += 0.5
                details.append(f"[WARN] Alt incomplet ({alt_ratio:.0f}%, {images_with_alt}/{len(images)})")
            else:
                details.append(f"[KO] Alt manquant ({alt_ratio:.0f}%, {images_with_alt}/{len(images)})")
        else:
            score += 0.5
            details.append("[INFO] Aucune image sur la page")

        # === Critere 7 : URL Canonique ===
        canonical = soup.find('link', rel='canonical')
        if canonical and canonical.get('href'):
            score += 1
            details.append(f"[OK] Canonical: {truncate_text(canonical['href'], 50)}")
        else:
            details.append("[KO] Pas de balise canonical")

        # === Critere 8 : Meta Robots ===
        robots_meta = soup.find('meta', attrs={'name': 'robots'})
        if robots_meta:
            robots_content = robots_meta.get('content', '').lower()
            if 'noindex' in robots_content or 'nofollow' in robots_content:
                details.append(f"[WARN] Robots restrictif: {robots_content}")
            else:
                score += 1
                details.append(f"[OK] Meta robots: {robots_content}")
        else:
            score += 0.5
            details.append("[INFO] Pas de meta robots (indexation par defaut)")

        # === Critere 9 : HTTPS ===
        if response.url.startswith('https://'):
            score += 1
            details.append("[OK] HTTPS active")
        else:
            details.append("[WARN] Site en HTTP (non securise)")

        # === Critere 10 : Temps de chargement ===
        if response_time < 1.0:
            score += 1
            details.append(f"[OK] Temps de reponse: {response_time:.2f}s")
        elif response_time < 3.0:
            score += 0.5
            details.append(f"[WARN] Temps de reponse moyen: {response_time:.2f}s")
        else:
            details.append(f"[KO] Temps de reponse lent: {response_time:.2f}s")

        # Arrondi du score final
        score = round(score, 1)

        logger.info(f"Audit termine pour {url}: Score {score}/10")
        return score, details, response.status_code

    except requests.exceptions.HTTPError as e:
        status_code = e.response.status_code if e.response else 0
        error_msg = handle_request_exception(e, url)
        logger.error(error_msg)
        return 0, [error_msg], status_code
        
    except requests.exceptions.RequestException as e:
        # Autres erreurs reseaux
        error_msg = handle_request_exception(e, url)
        logger.error(error_msg)
        return 0, [error_msg], 0

    except Exception as e:
        # Gestion des erreurs inattendues
        error_msg = f"Erreur inattendue: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return 0, [error_msg], 0
        

# === Point d'entree de test du module ===
# Permet de tester le module independamment
if __name__ == "__main__":
    from .utils import setup_logging

    # Configuration du logging pour le test
    setup_logging(verbose=True)

    print("=" * 60)
    print("TEST DU MODULE SEO SCORE")
    print("=" * 60)

    # URL de test
    test_url = "https://unit-academie.fr/"

    print(f"\nAudit SEO de: {test_url}")
    print("-" * 60)

    # Execution du test
    score, details = audit_seo(test_url)

    print(f"\n[SCORE SEO: {score}/10]")
    print("-" * 60)

    # Affichage des details
    for detail in details:
        print(detail)

    print("=" * 60)
    
        
        
        
        
        
        
        