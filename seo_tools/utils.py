"""
Module utilitaire pour SEO Tools.

Contient des fonctions communes utilisees par tous les modules :
- Configuration du logging
- Validation des URLs
- Formatage des resultats
- Gestion des erreurs HTTP

Usage:
    from seo_tools.utils import setup_logging, validate_url, format_list
"""

import logging
import logging.handlers
import sys
from urllib.parse import urlparse
import validators
from colorlog import ColoredFormatter
from .config import config


def setup_logging(verbose=False, silent_console=False):
    """
    Configure le systeme de logging de l'application.

    Configure deux handlers :
    - Console avec couleurs pour un retour visuel immediat (desactivable)
    - Fichier rotatif pour garder un historique des operations

    Args:
        verbose (bool): Si True, affiche les logs DEBUG, sinon INFO
        silent_console (bool): Si True, n'affiche rien sur la console (pour mode JSON)

    Returns:
        logging.Logger: Logger configure pour l'application
    """
    # Niveau de log selon le mode verbose
    log_level = logging.DEBUG if verbose else getattr(logging, config.LOG_LEVEL)

    # Configuration du logger principal
    logger = logging.getLogger('seo_tools')
    logger.setLevel(log_level)

    # Suppression des handlers existants pour eviter les doublons
    logger.handlers.clear()

    # === Handler pour la console avec couleurs ===
    if not silent_console:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(log_level)

        # Format colore pour une meilleure lisibilite
        console_format = ColoredFormatter(
            '%(log_color)s[%(levelname)-8s]%(reset)s %(message)s',
            log_colors={
                'DEBUG': 'cyan',
                'INFO': 'green',
                'WARNING': 'yellow',
                'ERROR': 'red',
                'CRITICAL': 'red,bg_white',
            }
        )
        console_handler.setFormatter(console_format)
        logger.addHandler(console_handler)

    # === Handler pour le fichier avec rotation ===
    try:
        # Rotation : 5 fichiers de 5 MB max
        file_handler = logging.handlers.RotatingFileHandler(
            config.get_log_path(),
            maxBytes=5 * 1024 * 1024,  # 5 MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)  # Tout logger dans le fichier

        # Format detaille pour le fichier
        file_format = logging.Formatter(
            '%(asctime)s - %(name)s - [%(levelname)s] - %(funcName)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_format)
        logger.addHandler(file_handler)

    except Exception as e:
        logger.warning(f"Impossible de creer le fichier de log: {e}")

    # Eviter la propagation aux loggers parents
    logger.propagate = False

    return logger


def validate_url(url):
    """
    Valide qu'une URL est bien formee et utilise un protocole autorise.

    Verifie :
    - Format general de l'URL
    - Protocole (http/https uniquement)
    - Presence d'un domaine

    Args:
        url (str): URL a valider

    Returns:
        tuple: (bool, str) - (valide?, message d'erreur ou URL normalisee)

    Examples:
        >>> validate_url("https://example.com")
        (True, "https://example.com")

        >>> validate_url("ftp://example.com")
        (False, "Protocole non autorise: ftp. Utilisez http ou https.")

        >>> validate_url("pas une url")
        (False, "URL invalide: format incorrect")
    """
    # Suppression des espaces
    url = url.strip()

    # Ajout automatique de https:// si pas de protocole
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url

    # Validation du format avec la librairie validators
    if not validators.url(url):
        return False, "URL invalide: format incorrect"

    # Parse de l'URL pour verification supplementaire
    parsed = urlparse(url)

    # Verification du protocole
    if parsed.scheme not in config.ALLOWED_SCHEMES:
        return False, f"Protocole non autorise: {parsed.scheme}. Utilisez http ou https."

    # Verification de la presence d'un domaine
    if not parsed.netloc:
        return False, "URL invalide: domaine manquant"

    return True, url


def format_list(items, separator=", ", empty_message="Aucun"):
    """
    Formate une liste d'elements en chaine de caracteres.

    Args:
        items (list, set, tuple): Elements a formater
        separator (str): Separateur entre les elements
        empty_message (str): Message si la liste est vide

    Returns:
        str: Chaine formatee

    Examples:
        >>> format_list(['a', 'b', 'c'])
        'a, b, c'

        >>> format_list([])
        'Aucun'

        >>> format_list(['seul'])
        'seul'
    """
    if not items:
        return empty_message

    # Conversion en liste si necessaire et suppression des doublons
    if isinstance(items, (set, tuple)):
        items = list(items)

    # Tri pour ordre deterministe
    items = sorted(set(items))

    return separator.join(str(item) for item in items)


def handle_request_exception(exception, url):
    """
    Gere les exceptions des requetes HTTP et retourne un message explicite.

    Categorise les erreurs pour fournir un message clair a l'utilisateur.

    Args:
        exception (Exception): Exception capturee
        url (str): URL qui a cause l'erreur

    Returns:
        str: Message d'erreur comprehensible

    Examples:
        >>> from requests.exceptions import Timeout
        >>> handle_request_exception(Timeout(), "https://example.com")
        'Timeout: Le site https://example.com ne repond pas'
    """
    import requests

    logger = logging.getLogger('seo_tools')

    # Timeout
    if isinstance(exception, requests.exceptions.Timeout):
        logger.warning(f"Timeout lors de l'acces a {url}")
        return f"Timeout: Le site {url} ne repond pas"

    # Erreur de connexion (DNS, reseau, etc.)
    elif isinstance(exception, requests.exceptions.ConnectionError):
        logger.warning(f"Erreur de connexion a {url}")
        return f"Erreur de connexion: Impossible de joindre {url}"

    # Erreur SSL/TLS
    elif isinstance(exception, requests.exceptions.SSLError):
        logger.warning(f"Erreur SSL pour {url}")
        return f"Erreur SSL: Certificat invalide pour {url}"

    # Trop de redirections
    elif isinstance(exception, requests.exceptions.TooManyRedirects):
        logger.warning(f"Trop de redirections pour {url}")
        return f"Erreur: Trop de redirections pour {url}"

    # Erreur HTTP (4xx, 5xx)
    elif isinstance(exception, requests.exceptions.HTTPError):
        status_code = exception.response.status_code if exception.response else 'inconnu'
        logger.warning(f"Erreur HTTP {status_code} pour {url}")
        return f"Erreur HTTP {status_code}: {url}"

    # Erreur generique
    else:
        logger.error(f"Erreur inattendue pour {url}: {exception}", exc_info=True)
        return f"Erreur: {str(exception)}"


def truncate_text(text, max_length=100, suffix="..."):
    """
    Tronque un texte s'il depasse une longueur maximale.

    Args:
        text (str): Texte a tronquer
        max_length (int): Longueur maximale
        suffix (str): Suffixe a ajouter si tronque

    Returns:
        str: Texte tronque si necessaire

    Examples:
        >>> truncate_text("Ceci est un texte tres long", 10)
        'Ceci es...'
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def create_result_dict(url, **kwargs):
    """
    Cree un dictionnaire de resultats standardise.

    Args:
        url (str): URL analysee
        **kwargs: Paires cle-valeur des resultats

    Returns:
        dict: Dictionnaire avec l'URL et les resultats

    Examples:
        >>> create_result_dict("https://example.com", emails="test@example.com", score=4)
        {'url': 'https://example.com', 'emails': 'test@example.com', 'score': 4}
    """
    result = {'url': url}
    result.update(kwargs)
    return result
