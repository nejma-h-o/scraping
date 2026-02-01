"""
Module Tech Stack - Detection des technologies d'un site web.

Ce module utilise une API externe pour identifier les technologies utilisees
par un site web (CMS, frameworks, bibliotheques, serveurs, etc.).

Usage:
    from seo_tools.teck_stack import detect_tech

    techs = detect_tech("https://example.com")
    print(techs)  # Retourne: "WordPress,PHP,MySQL,Nginx"
"""

import logging
import requests
from .config import config
from .utils import format_list

# Configuration du logger pour ce module
logger = logging.getLogger('seo_tools.tech_stack')


def detect_tech(url, api_url=None, timeout=None):
    """
    Detecte les technologies utilisees par un site web via une API externe.

    Cette fonction interroge une API qui analyse le site et retourne
    la liste des technologies detectees (CMS, frameworks, serveurs, etc.).

    Args:
        url (str): URL du site a analyser (avec ou sans protocole)
        api_url (str, optional): URL de l'API d'analyse.
                                 Si None, utilise la valeur de config
        timeout (int, optional): Timeout de la requete en secondes.
                                 Si None, utilise API_TIMEOUT de config

    Returns:
        str: Technologies detectees separees par des virgules, ou "Aucune detectee"
             En cas d'erreur, retourne un message d'erreur explicite

    Examples:
        >>> detect_tech("https://example.com")
        'Nginx,PHP,WordPress'

        >>> detect_tech("https://example.com", timeout=20)
        'React,Node.js,Express'

    Note:
        Cette fonction depend d'une API externe. En cas d'indisponibilite,
        elle retournera un message d'erreur approprie.
    """
    # Utilisation des valeurs par defaut si non specifiees
    if api_url is None:
        api_url = config.TECH_API_URL

    if timeout is None:
        timeout = config.API_TIMEOUT

    logger.info(f"Detection des technologies pour: {url}")
    logger.debug(f"API utilisee: {api_url}")

    try:
        # Preparation de la requete POST vers l'API
        payload = {"url": url}
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }

        # Appel a l'API avec timeout specifique
        response = requests.post(
            api_url,
            json=payload,
            headers=headers,
            timeout=timeout
        )

        # Log du status code
        logger.debug(f"Status code API: {response.status_code}")

        # Verification du status HTTP
        if response.status_code == 200:
            try:
                data = response.json()

                # Extraction de la liste des technologies
                techno_list = data.get("technologies", [])

                if not techno_list:
                    logger.info(f"Aucune technologie detectee pour {url}")
                    return "Aucune detectee"

                # Extraction des noms de technologies
                techs = []
                for tech in techno_list:
                    # L'API peut retourner differents formats
                    if isinstance(tech, dict):
                        name = tech.get('name', tech.get('technology', ''))
                    else:
                        name = str(tech)

                    if name:
                        techs.append(name)

                if techs:
                    logger.info(f"{len(techs)} technologie(s) detectee(s) pour {url}")
                    return format_list(techs)
                else:
                    return "Aucune detectee"

            except ValueError as json_error:
                # Erreur de parsing JSON
                error_msg = f"Reponse API invalide: impossible de parser le JSON"
                logger.error(f"{error_msg} - {json_error}")
                return error_msg

        elif response.status_code == 400:
            error_msg = "Erreur API: URL invalide ou malformee"
            logger.warning(error_msg)
            return error_msg

        elif response.status_code == 429:
            error_msg = "Erreur API: Limite de requetes depassee"
            logger.warning(error_msg)
            return error_msg

        elif response.status_code == 503:
            error_msg = "Erreur API: Service temporairement indisponible"
            logger.warning(error_msg)
            return error_msg

        else:
            # Autres erreurs HTTP
            error_msg = f"Erreur HTTP {response.status_code}"
            logger.error(error_msg)
            return error_msg

    except requests.exceptions.Timeout:
        error_msg = f"Timeout: L'API ne repond pas (>{timeout}s)"
        logger.error(error_msg)
        return error_msg

    except requests.exceptions.ConnectionError:
        error_msg = f"Erreur de connexion: API inaccessible ({api_url})"
        logger.error(error_msg)
        return error_msg

    except requests.exceptions.RequestException as e:
        error_msg = f"Erreur requete API: {str(e)}"
        logger.error(error_msg)
        return error_msg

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
    print("TEST DU MODULE TECH STACK")
    print("=" * 60)

    # URL de test
    test_url = "https://unit-academie.fr/"

    print(f"\nAnalyse de: {test_url}")
    print("-" * 60)

    # Execution du test
    result = detect_tech(test_url)

    print(f"\nTechnologies: {result}")
    print("=" * 60)              