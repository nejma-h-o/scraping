"""
Module Metadata Audit - Analyse des métadonnées avancées et structured data.

Vérifie la présence et la qualité de:
- Schema.org (JSON-LD)
- Open Graph
- Twitter Cards
- Favicon
- Sitemap.xml
- Robots.txt

Usage:
    from seo_tools.metadata_audit import audit_metadata
    result = audit_metadata("https://example.com")
"""

import logging
import json
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from .config import config
from .utils import handle_request_exception

logger = logging.getLogger('seo_tools.metadata_audit')


def audit_metadata(url, timeout=None):
    """Analyse les métadonnées et données structurées."""
    if timeout is None:
        timeout = config.DEFAULT_TIMEOUT

    logger.info(f"Analyse des métadonnées pour: {url}")

    result = {
        'schema_org': [],
        'open_graph': {},
        'twitter_cards': {},
        'favicon': False,
        'sitemap': False,
        'robots_txt': False,
        'metadata_score': 0,
        'details': [],
        'recommendations': []
    }

    try:
        response = requests.get(url, headers=config.HTTP_HEADERS, timeout=timeout, allow_redirects=True)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')
        parsed_url = urlparse(response.url)
        base_url = f"{parsed_url.scheme}://{parsed_url.netloc}"

        # === Schema.org (JSON-LD) ===
        json_ld_scripts = soup.find_all('script', type='application/ld+json')
        for script in json_ld_scripts:
            try:
                data = json.loads(script.string)
                schema_type = data.get('@type', 'Unknown')
                result['schema_org'].append(schema_type)
            except:
                pass

        # === Open Graph ===
        og_tags = soup.find_all('meta', property=lambda x: x and x.startswith('og:'))
        for tag in og_tags:
            prop = tag.get('property', '').replace('og:', '')
            content = tag.get('content', '')
            if prop and content:
                result['open_graph'][prop] = content

        # === Twitter Cards ===
        twitter_tags = soup.find_all('meta', attrs={'name': lambda x: x and x.startswith('twitter:')})
        for tag in twitter_tags:
            name = tag.get('name', '').replace('twitter:', '')
            content = tag.get('content', '')
            if name and content:
                result['twitter_cards'][name] = content

        # === Favicon ===
        favicon = soup.find('link', rel=lambda x: x and 'icon' in x.lower())
        result['favicon'] = bool(favicon)

        # === Sitemap.xml ===
        sitemap_url = urljoin(base_url, '/sitemap.xml')
        try:
            sitemap_response = requests.head(sitemap_url, timeout=5, allow_redirects=True)
            result['sitemap'] = sitemap_response.status_code == 200
        except:
            result['sitemap'] = False

        # === Robots.txt ===
        robots_url = urljoin(base_url, '/robots.txt')
        try:
            robots_response = requests.head(robots_url, timeout=5, allow_redirects=True)
            result['robots_txt'] = robots_response.status_code == 200
        except:
            result['robots_txt'] = False

        # === Calcul du score ===
        score = 0
        details = []
        recommendations = []

        # Schema.org (3 points)
        if len(result['schema_org']) >= 2:
            score += 3
            details.append(f"[OK] Schema.org riche: {', '.join(result['schema_org'])}")
        elif len(result['schema_org']) == 1:
            score += 2
            details.append(f"[OK] Schema.org présent: {result['schema_org'][0]}")
            recommendations.append("Ajouter plus de données structurées (FAQ, Product, etc.)")
        else:
            details.append("[KO] Aucun Schema.org détecté")
            recommendations.append("PRIORITAIRE: Ajouter Schema.org (JSON-LD) pour rich snippets")

        # Open Graph (2 points)
        og_required = {'title', 'description', 'image', 'url'}
        og_present = set(result['open_graph'].keys())
        if og_required.issubset(og_present):
            score += 2
            details.append(f"[OK] Open Graph complet ({len(result['open_graph'])} balises)")
        elif len(result['open_graph']) > 0:
            score += 1
            missing = og_required - og_present
            details.append(f"[WARN] Open Graph incomplet, manque: {', '.join(missing)}")
            recommendations.append(f"Ajouter les balises OG manquantes: {', '.join(missing)}")
        else:
            details.append("[KO] Pas d'Open Graph")
            recommendations.append("Ajouter Open Graph pour partage sur réseaux sociaux")

        # Twitter Cards (1 point)
        if len(result['twitter_cards']) >= 3:
            score += 1
            details.append(f"[OK] Twitter Cards présent ({len(result['twitter_cards'])} balises)")
        elif len(result['twitter_cards']) > 0:
            score += 0.5
            details.append("[WARN] Twitter Cards incomplet")
            recommendations.append("Compléter Twitter Cards (card, title, description, image)")
        else:
            details.append("[INFO] Pas de Twitter Cards")
            recommendations.append("Ajouter Twitter Cards pour optimiser partage Twitter")

        # Favicon (1 point)
        if result['favicon']:
            score += 1
            details.append("[OK] Favicon présent")
        else:
            details.append("[WARN] Pas de favicon")
            recommendations.append("Ajouter un favicon pour l'identité visuelle")

        # Sitemap (2 points)
        if result['sitemap']:
            score += 2
            details.append("[OK] Sitemap.xml accessible")
        else:
            details.append("[KO] Sitemap.xml introuvable")
            recommendations.append("PRIORITAIRE: Créer et soumettre un sitemap.xml à Google")

        # Robots.txt (1 point)
        if result['robots_txt']:
            score += 1
            details.append("[OK] Robots.txt présent")
        else:
            details.append("[WARN] Robots.txt introuvable")
            recommendations.append("Créer un fichier robots.txt pour guider les crawlers")

        result['metadata_score'] = round(score, 1)
        result['details'] = details
        result['recommendations'] = recommendations

        logger.info(f"Audit métadonnées terminé: Score {result['metadata_score']}/10")
        return result

    except requests.exceptions.RequestException as e:
        error_msg = handle_request_exception(e, url)
        logger.error(error_msg)
        result['details'] = [error_msg]
        return result
    except Exception as e:
        error_msg = f"Erreur inattendue: {str(e)}"
        logger.error(error_msg, exc_info=True)
        result['details'] = [error_msg]
        return result


if __name__ == "__main__":
    from .utils import setup_logging
    setup_logging(verbose=True)

    test_url = "https://www.python.org/"
    result = audit_metadata(test_url)

    print(f"\n[SCORE MÉTADONNÉES: {result['metadata_score']}/10]")
    print(f"Schema.org: {result['schema_org']}")
    print(f"Open Graph: {len(result['open_graph'])} balises")
    print(f"Sitemap: {'Oui' if result['sitemap'] else 'Non'}")
