"""
Module Email Finder - Extraction des emails d'une page web.

Ce module permet d'extraire tous les emails valides presents sur une page web.
Il utilise des expressions regulieres pour identifier les adresses email et
filtre les faux positifs courants (images, fichiers).

Usage:
    from seo_tools.email_finder import find_emails

    emails = find_emails("https://example.com")
    print(emails)  # Retourne: "contact@example.com,info@example.com"
"""

import logging
import re
import requests
from .config import config
from .utils import handle_request_exception, format_list

# Configuration du logger pour ce module
logger = logging.getLogger('seo_tools.email_finder')


def find_emails(url, timeout=None):
    """
    Extrait tous les emails valides presents sur une page web.

    La fonction effectue les operations suivantes :
    1. Recupere le contenu HTML de la page
    2. Recherche tous les patterns correspondant a des emails
    3. Filtre les faux positifs (extensions d'images, etc.)
    4. Dedoublonne et retourne la liste

    Args:
        url (str): URL du site a analyser (avec ou sans protocole)
        timeout (int, optional): Timeout de la requete en secondes.
                                 Si None, utilise la valeur par defaut de config

    Returns:
        str: Emails trouves separes par des virgules, ou "Aucun" si vide
             En cas d'erreur, retourne un message d'erreur explicite

    Examples:
        >>> find_emails("https://example.com")
        'contact@example.com,info@example.com'

        >>> find_emails("https://example.com", timeout=5)
        'Aucun'

    Note:
        Les emails sont automatiquement dedoublonnes et tries par ordre alphabetique
    """
    # Utilisation du timeout par defaut si non specifie
    if timeout is None:
        timeout = config.DEFAULT_TIMEOUT

    logger.info(f"Recherche d'emails sur: {url}")

    try:
        # Requete HTTP avec headers professionnels pour eviter les blocages
        response = requests.get(
            url,
            headers=config.HTTP_HEADERS,
            timeout=timeout,
            allow_redirects=True  # Suivre les redirections automatiquement
        )

        # Verification du status HTTP
        response.raise_for_status()

        # Pattern regex ameliore pour les emails
        # Respecte la RFC 5322 de maniere simplifiee
        pattern = r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b'

        # Extraction de tous les emails
        emails = re.findall(pattern, response.text, re.IGNORECASE)

        # Filtrage des faux positifs communs
        # Extensions d'images/fichiers souvent confondues avec des emails
        false_positive_extensions = [
            '.png@', '.jpg@', '.jpeg@', '.gif@', '.svg@',
            '.css@', '.js@', '.woff@', '.ttf@'
        ]

        # Filtrage et normalisation (lowercase pour deduplication)
        filtered_emails = set()
        for email in emails:
            email_lower = email.lower()

            # Ignorer les faux positifs
            if any(ext in email_lower for ext in false_positive_extensions):
                logger.debug(f"Email ignore (faux positif): {email}")
                continue

            # Ignorer les emails trop courts ou invalides
            if len(email) < 6 or email.count('@') != 1:
                logger.debug(f"Email ignore (invalide): {email}")
                continue

            filtered_emails.add(email_lower)

        # Log du resultat
        if filtered_emails:
            logger.info(f"{len(filtered_emails)} email(s) trouve(s) sur {url}")
        else:
            logger.info(f"Aucun email trouve sur {url}")

        # Formatage et retour
        return format_list(filtered_emails)

    except Exception as e:
        # Gestion des erreurs inattendues
        error_msg = f"Erreur inattendue: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return error_msg

def scrape_emails_from_text(text):
    """
    Extrait les emails d'un texte brut avec regex.
    """
    pattern = r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b'
    emails = re.findall(pattern, text, re.IGNORECASE)
    
    false_positive_extensions = [
        '.png@', '.jpg@', '.jpeg@', '.gif@', '.svg@',
        '.css@', '.js@', '.woff@', '.ttf@', '.png', '.jpg', '.jpeg', '.gif'
    ]
    
    valid_emails = set()
    for email in emails:
        email_lower = email.lower()
        # Filtrage des faux positifs
        if any(ext in email_lower for ext in false_positive_extensions):
            continue
        if len(email) < 6 or email.count('@') != 1:
            continue
        valid_emails.add(email_lower)
        
    return valid_emails

def find_emails(url, timeout=None, deep_search=True):
    """
    Extrait tous les emails valides presents sur une page web et ses pages de contact.

    La fonction effectue les operations suivantes :
    1. Recupere le contenu HTML de la page d'accueil
    2. Recherche les emails
    3. Si deep_search=True, cherche des liens vers 'contact', 'mentions', etc.
    4. Scrape ces pages supplementaires
    5. Dedoublonne et retourne la liste

    Args:
        url (str): URL du site a analyser
        timeout (int, optional): Timeout de la requete
        deep_search (bool): Si True, crwaler les pages probables (contact, legal...)

    Returns:
        str: Emails trouves separes par des virgules, ou "Aucun"
    """
    if timeout is None:
        timeout = config.DEFAULT_TIMEOUT

    logger.info(f"Recherche d'emails sur: {url} (Deep search: {deep_search})")

    collected_emails = set()
    visited_urls = set()
    
    # Normalisation URL de base pour eviter de sortir du domaine
    from urllib.parse import urlparse, urljoin
    base_domain = urlparse(url).netloc

    # Liste des pages a visiter (file d'attente)
    urls_to_visit = [url]
    
    # Mots-cles pour identifier les pages de contact si on doit crawler
    contact_keywords = ['contact', 'nous-contacter', 'mentions-legales', 'legal', 'propos', 'about', 'cgv', 'cgu']
    
    try:
        # 1. Analyse de la home
        try:
            response = requests.get(url, headers=config.HTTP_HEADERS, timeout=timeout)
            response.raise_for_status()
            home_html = response.text
            visited_urls.add(url)
            
            # Extraction emails home
            emails_home = scrape_emails_from_text(home_html)
            collected_emails.update(emails_home)
            logger.info(f"Home: {len(emails_home)} emails trouves")
            
            # Si deep_search activé, on cherche des liens pertinents
            if deep_search:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(home_html, 'html.parser')
                
                # Trouver les liens
                for a_tag in soup.find_all('a', href=True):
                    href = a_tag['href']
                    full_url = urljoin(url, href)
                    
                    # Verification domaine (rester sur le meme site)
                    if urlparse(full_url).netloc != base_domain:
                        continue
                        
                    # Verification pertinence (mot cle dans l'URL ou le texte du lien)
                    link_text = a_tag.get_text().lower()
                    link_url_lower = full_url.lower()
                    
                    is_relevant = any(kw in link_url_lower for kw in contact_keywords) or \
                                  any(kw in link_text for kw in contact_keywords)
                                  
                    if is_relevant and full_url not in visited_urls:
                        # On limite le nombre de pages probables (max 5 pour ne pas etre trop long)
                        if len(urls_to_visit) < 6:
                            urls_to_visit.append(full_url)
                            visited_urls.add(full_url)

        except requests.exceptions.RequestException as e:
            logger.error(f"Erreur HTTP sur {url}: {e}")
            return handle_request_exception(e, url)

        # 2. Analyse des pages supplementaires identifiees
        # On commence a l'index 1 car l'index 0 (home) est deja fait
        for sub_url in urls_to_visit[1:]:
            try:
                logger.info(f"Scanning page secondaire: {sub_url}")
                resp = requests.get(sub_url, headers=config.HTTP_HEADERS, timeout=timeout/2) # Timeout reduit pour les subpages
                if resp.status_code == 200:
                    sub_emails = scrape_emails_from_text(resp.text)
                    if sub_emails:
                        logger.info(f"  -> {len(sub_emails)} emails trouves sur {sub_url}")
                        collected_emails.update(sub_emails)
            except Exception as e:
                logger.warning(f"Echec scan {sub_url}: {e}")
                continue

        # Resultat
        if collected_emails:
            logger.info(f"Total: {len(collected_emails)} emails uniques trouves")
            return format_list(collected_emails)
        else:
            return "Aucun"

    except Exception as e:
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
    print("TEST DU MODULE EMAIL FINDER")
    print("=" * 60)

    # URL de test
    test_url = "https://unit-academie.fr/"

    print(f"\nAnalyse de: {test_url}")
    print("-" * 60)

    # Execution du test
    result = find_emails(test_url)

    print(f"\nResultat: {result}")
    print("=" * 60)

        
        
