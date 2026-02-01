"""
Module Social Checker - Detection des liens vers les reseaux sociaux.

Ce module analyse une page web pour identifier tous les liens pointant vers
des reseaux sociaux. Il supporte les principaux reseaux et peut detecter
les liens meme s'ils sont dans des formats varies (subdomains, parametres, etc.).

Usage:
    from seo_tools.social_checker import check_social

    socials = check_social("https://example.com")
    print(socials)  # Retourne: "Facebook,LinkedIn,X/Twitter"
"""

import logging
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from .config import config
from .utils import handle_request_exception, format_list

# Configuration du logger pour ce module
logger = logging.getLogger('seo_tools.social_checker')


def check_social(url, timeout=None):
    """
    Detecte tous les reseaux sociaux lies depuis une page web.

    La fonction effectue les operations suivantes :
    1. Recupere le contenu HTML de la page
    2. Parse tous les liens <a href="...">
    3. Identifie les domaines de reseaux sociaux
    4. Dedoublonne et retourne la liste

    Args:
        url (str): URL du site a analyser
        timeout (int, optional): Timeout de la requete en secondes.
                                 Si None, utilise la valeur par defaut de config

    Returns:
        str: Reseaux sociaux trouves separes par des virgules, ou "Aucun" si vide
             En cas d'erreur, retourne un message d'erreur explicite

    Examples:
        >>> check_social("https://example.com")
        'Facebook,LinkedIn,X/Twitter'

        >>> check_social("https://example.com", timeout=5)
        'Aucun'

    Note:
        Les reseaux sont automatiquement dedoublonnes et tries par ordre alphabetique.
        La detection fonctionne meme pour les liens raccourcis ou les subdomains.
    """
    # Utilisation du timeout par defaut si non specifie
    if timeout is None:
        timeout = config.DEFAULT_TIMEOUT

    logger.info(f"Recherche de reseaux sociaux sur: {url}")

    # Mapping exhaustif des domaines vers les noms de reseaux
    # Inclut les variantes courantes et subdomains
    social_domains = {
        "linkedin.com": "LinkedIn",
        "facebook.com": "Facebook",
        "fb.com": "Facebook", 
        "x.com": "X/Twitter",
        "twitter.com": "X/Twitter",
        "instagram.com": "Instagram",
        "youtube.com": "YouTube",
        "youtu.be": "YouTube",
        "tiktok.com": "TikTok",
        "pinterest.com": "Pinterest",
        "snapchat.com": "Snapchat",
        "whatsapp.com": "WhatsApp",
        "t.me": "Telegram",
        "telegram.org": "Telegram",
        "reddit.com": "Reddit",
        "discord.gg": "Discord",
        "discord.com": "Discord",
        "twitch.tv": "Twitch",
        "github.com": "GitHub",
        "medium.com": "Medium"
    }

    try:
        # Requete HTTP avec headers professionnels pour eviter les blocages
        response = requests.get(
            url,
            headers=config.HTTP_HEADERS,
            timeout=timeout,
            allow_redirects=True
        )

        # Verification du status HTTP
        response.raise_for_status()

        # Parsing HTML avec BeautifulSoup
        soup = BeautifulSoup(response.content, 'html.parser')

        # Set pour stocker les reseaux trouves (evite les doublons)
        found_social = set()

        # Parcours de tous les liens de la page
        for link in soup.find_all('a', href=True):
            href = link['href'].lower().strip()

            # Ignorer les liens vides ou ancres
            if not href or href.startswith('#') or href.startswith('mailto:'):
                continue

            # Parse l'URL pour extraire le domaine
            try:
                # Ajouter le protocole si absent pour parser correctement
                if not href.startswith(('http://', 'https://', '//')):
                    if href.startswith('/'):
                        continue  # Lien relatif, pas un reseau social
                    href = 'https://' + href

                # Suppression du // en debut si present
                if href.startswith('//'):
                    href = 'https:' + href

                parsed = urlparse(href)
                domain = parsed.netloc

                # Supprimer les sous-domaines www
                domain = domain.replace('www.', '')

                # Recherche dans notre dictionnaire de reseaux
                for social_domain, social_name in social_domains.items():
                    if social_domain in domain:
                        found_social.add(social_name)
                        logger.debug(f"Reseau social trouve: {social_name} ({href})")
                        break  # Eviter les matches multiples pour un meme lien

            except Exception as parse_error:
                # Si le parsing echoue, on continue avec les autres liens
                logger.debug(f"Impossible de parser le lien: {href} - {parse_error}")
                continue

        # Log du resultat
        if found_social:
            logger.info(f"{len(found_social)} reseau(x) social(aux) trouve(s) sur {url}")
        else:
            logger.info(f"Aucun reseau social trouve sur {url}")

        # Formatage et retour
        return format_list(found_social)

    except requests.exceptions.RequestException as e:
        # Gestion des erreurs HTTP avec messages explicites
        error_msg = handle_request_exception(e, url)
        logger.error(error_msg)
        return error_msg

    except Exception as e:
        # Gestion des erreurs inattendues
        error_msg = f"Erreur inattendue: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg    


# === Point d'entree de test du module ===
# Permet de tester le module independamment
if __name__ == "__main__":
    from .utils import setup_logging

    # Configuration du logging pour le test
    setup_logging(verbose=True)

    print("=" * 60)
    print("TEST DU MODULE SOCIAL CHECKER")
    print("=" * 60)

    # URL de test
    test_url = "https://unit-academie.fr/"

    print(f"\nAnalyse de: {test_url}")
    print("-" * 60)

    # Execution du test
    result = check_social(test_url)

    print(f"\nReseaux sociaux: {result}")
    print("=" * 60)              