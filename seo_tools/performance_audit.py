"""
Module Performance Audit - Analyse des performances et Core Web Vitals.

Ce module évalue les performances d'un site web en analysant :
- Le temps de chargement total
- La taille de la page (HTML, CSS, JS, images)
- Le nombre de requêtes HTTP
- La compression (GZIP/Brotli)
- Les headers de cache

Ces métriques sont essentielles pour le SEO (Google Core Web Vitals)
et l'expérience utilisateur.

Usage:
    from seo_tools.performance_audit import audit_performance

    result = audit_performance("https://example.com")
    print(f"Score: {result['performance_score']}/10")
"""

import logging
import time
import requests
from bs4 import BeautifulSoup
from .config import config
from .utils import handle_request_exception

# Configuration du logger pour ce module
logger = logging.getLogger('seo_tools.performance_audit')


def audit_performance(url, timeout=None):
    """
    Analyse les performances d'un site web.

    Évalue plusieurs critères de performance :
    1. Temps de chargement total (<1s excellent, <3s bon, >3s lent)
    2. Taille de la page (<500KB excellent, <2MB bon, >2MB lourd)
    3. Nombre de requêtes (<50 excellent, <100 bon, >100 excessif)
    4. Compression activée (GZIP ou Brotli)
    5. Headers de cache (Cache-Control, Expires)

    Args:
        url (str): URL du site à analyser
        timeout (int, optional): Timeout de la requête en secondes

    Returns:
        dict: {
            'load_time': float,           # Temps de chargement en secondes
            'page_size_kb': int,          # Taille totale en KB
            'html_size_kb': int,          # Taille HTML en KB
            'compression': str,            # Type de compression
            'cache_headers': bool,         # Headers de cache présents
            'performance_score': float,    # Score sur 10
            'details': list,               # Messages détaillés
            'recommendations': list        # Recommandations d'amélioration
        }

    Examples:
        >>> result = audit_performance("https://example.com")
        >>> print(f"Temps: {result['load_time']:.2f}s")
        Temps: 0.85s
        >>> print(f"Taille: {result['page_size_kb']}KB")
        Taille: 342KB
    """
    # Utilisation du timeout par défaut si non spécifié
    if timeout is None:
        timeout = config.DEFAULT_TIMEOUT

    logger.info(f"Analyse de performance pour: {url}")

    # Initialisation des résultats
    result = {
        'load_time': 0,
        'page_size_kb': 0,
        'html_size_kb': 0,
        'compression': 'Aucune',
        'cache_headers': False,
        'performance_score': 0,
        'details': [],
        'recommendations': []
    }

    try:
        # === Mesure du temps de chargement ===
        start_time = time.time()

        response = requests.get(
            url,
            headers=config.HTTP_HEADERS,
            timeout=timeout,
            allow_redirects=True
        )

        load_time = time.time() - start_time
        result['load_time'] = round(load_time, 2)

        # Vérification du status HTTP
        response.raise_for_status()

        logger.debug(f"Temps de chargement: {load_time:.2f}s")

        # === Analyse de la taille de la page ===
        # Taille du HTML brut
        html_size = len(response.content)
        result['html_size_kb'] = round(html_size / 1024, 2)

        # Parse du HTML pour compter les ressources externes
        soup = BeautifulSoup(response.content, 'html.parser')

        # Comptage des ressources (estimation)
        resources = {
            'css': len(soup.find_all('link', rel='stylesheet')),
            'js': len(soup.find_all('script', src=True)),
            'images': len(soup.find_all('img', src=True)),
            'fonts': len(soup.find_all('link', {'rel': 'preload', 'as': 'font'}))
        }

        total_resources = sum(resources.values())

        # Estimation de la taille totale (HTML + estimation des ressources)
        # En moyenne : CSS ~50KB, JS ~100KB, images ~50KB chacun
        estimated_total = html_size + (resources['css'] * 50 * 1024) + \
                         (resources['js'] * 100 * 1024) + \
                         (resources['images'] * 50 * 1024)

        result['page_size_kb'] = round(estimated_total / 1024, 2)

        logger.debug(f"Taille HTML: {result['html_size_kb']}KB, "
                    f"Estimation totale: {result['page_size_kb']}KB")

        # === Vérification de la compression ===
        content_encoding = response.headers.get('Content-Encoding', '').lower()

        if 'br' in content_encoding:
            result['compression'] = 'Brotli'
        elif 'gzip' in content_encoding:
            result['compression'] = 'GZIP'
        else:
            result['compression'] = 'Aucune'

        # === Vérification des headers de cache ===
        cache_control = response.headers.get('Cache-Control', '')
        expires = response.headers.get('Expires', '')
        etag = response.headers.get('ETag', '')

        result['cache_headers'] = bool(cache_control or expires or etag)

        # === Calcul du score de performance (sur 10) ===
        score = 0
        details = []
        recommendations = []

        # Critère 1 : Temps de chargement (3 points)
        if load_time < 1.0:
            score += 3
            details.append(f"[OK] Temps de chargement excellent: {load_time:.2f}s")
        elif load_time < 2.0:
            score += 2
            details.append(f"[OK] Temps de chargement bon: {load_time:.2f}s")
        elif load_time < 3.0:
            score += 1
            details.append(f"[WARN] Temps de chargement acceptable: {load_time:.2f}s")
            recommendations.append("Optimiser le temps de chargement (minification, CDN)")
        else:
            details.append(f"[KO] Temps de chargement lent: {load_time:.2f}s")
            recommendations.append("PRIORITAIRE: Réduire le temps de chargement (<3s)")

        # Critère 2 : Taille de la page (3 points)
        if result['page_size_kb'] < 500:
            score += 3
            details.append(f"[OK] Taille de page excellente: {result['page_size_kb']}KB")
        elif result['page_size_kb'] < 1000:
            score += 2
            details.append(f"[OK] Taille de page correcte: {result['page_size_kb']}KB")
        elif result['page_size_kb'] < 2000:
            score += 1
            details.append(f"[WARN] Taille de page importante: {result['page_size_kb']}KB")
            recommendations.append("Optimiser la taille des ressources (compression images)")
        else:
            details.append(f"[KO] Taille de page excessive: {result['page_size_kb']}KB")
            recommendations.append("PRIORITAIRE: Réduire drastiquement la taille de la page")

        # Critère 3 : Nombre de requêtes (2 points)
        if total_resources < 30:
            score += 2
            details.append(f"[OK] Nombre de ressources optimal: {total_resources}")
        elif total_resources < 50:
            score += 1
            details.append(f"[WARN] Nombre de ressources élevé: {total_resources}")
            recommendations.append("Réduire le nombre de requêtes (concaténation, sprites)")
        else:
            details.append(f"[KO] Trop de ressources: {total_resources}")
            recommendations.append("Combiner les fichiers CSS/JS pour réduire les requêtes")

        # Critère 4 : Compression (1 point)
        if result['compression'] != 'Aucune':
            score += 1
            details.append(f"[OK] Compression activée: {result['compression']}")
        else:
            details.append("[KO] Pas de compression")
            recommendations.append("Activer la compression GZIP ou Brotli sur le serveur")

        # Critère 5 : Cache (1 point)
        if result['cache_headers']:
            score += 1
            details.append("[OK] Headers de cache présents")
        else:
            details.append("[KO] Pas de headers de cache")
            recommendations.append("Configurer les headers Cache-Control pour améliorer le cache")

        # Résultats finaux
        result['performance_score'] = round(score, 1)
        result['details'] = details
        result['recommendations'] = recommendations

        logger.info(f"Audit de performance terminé: Score {result['performance_score']}/10")

        return result

    except requests.exceptions.RequestException as e:
        # Gestion des erreurs HTTP
        error_msg = handle_request_exception(e, url)
        logger.error(error_msg)

        result['details'] = [error_msg]
        result['recommendations'] = ["Vérifier que le site est accessible"]
        return result

    except Exception as e:
        # Gestion des erreurs inattendues
        error_msg = f"Erreur inattendue: {str(e)}"
        logger.error(error_msg, exc_info=True)

        result['details'] = [error_msg]
        result['recommendations'] = ["Contacter le support technique"]
        return result


# === Point d'entrée de test du module ===
if __name__ == "__main__":
    from .utils import setup_logging

    # Configuration du logging pour le test
    setup_logging(verbose=True)

    print("=" * 60)
    print("TEST DU MODULE PERFORMANCE AUDIT")
    print("=" * 60)

    # URL de test
    test_url = "https://www.python.org/"

    print(f"\nAnalyse de: {test_url}")
    print("-" * 60)

    # Execution du test
    result = audit_performance(test_url)

    print(f"\n[SCORE PERFORMANCE: {result['performance_score']}/10]")
    print("-" * 60)

    print(f"\nMétriques:")
    print(f"  Temps de chargement: {result['load_time']}s")
    print(f"  Taille HTML: {result['html_size_kb']}KB")
    print(f"  Taille totale estimée: {result['page_size_kb']}KB")
    print(f"  Compression: {result['compression']}")
    print(f"  Cache headers: {'Oui' if result['cache_headers'] else 'Non'}")

    print(f"\nDétails:")
    for detail in result['details']:
        print(f"  {detail}")

    if result['recommendations']:
        print(f"\nRecommandations:")
        for i, rec in enumerate(result['recommendations'], 1):
            print(f"  {i}. {rec}")

    print("=" * 60)
