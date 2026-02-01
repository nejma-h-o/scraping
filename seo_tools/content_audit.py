"""
Module Content Audit - Analyse de la qualité du contenu textuel.

Ce module évalue la qualité et la quantité du contenu d'un site :
- Nombre de mots (minimum 300 recommandé pour SEO)
- Lisibilité du texte
- Mots-clés principaux et leur densité
- Langue détectée
- Structure du contenu

Usage:
    from seo_tools.content_audit import audit_content

    result = audit_content("https://example.com")
    print(f"Mots: {result['word_count']}, Score: {result['content_score']}/10")
"""

import logging
import re
from collections import Counter
import requests
from bs4 import BeautifulSoup
from .config import config
from .utils import handle_request_exception

# Configuration du logger pour ce module
logger = logging.getLogger('seo_tools.content_audit')


def audit_content(url, timeout=None):
    """
    Analyse la qualité et la quantité du contenu textuel.

    Critères évalués :
    1. Nombre de mots (>300 bon pour SEO)
    2. Ratio texte/HTML (>15% bon)
    3. Mots-clés principaux (top 10)
    4. Densité de mots-clés (<3% pour éviter keyword stuffing)
    5. Balises d'emphase (strong, em, b, i)

    Args:
        url (str): URL du site à analyser
        timeout (int, optional): Timeout de la requête

    Returns:
        dict: {
            'word_count': int,
            'text_html_ratio': float,
            'top_keywords': list,
            'keyword_density': dict,
            'emphasis_tags': int,
            'content_score': float,
            'details': list,
            'recommendations': list
        }
    """
    if timeout is None:
        timeout = config.DEFAULT_TIMEOUT

    logger.info(f"Analyse du contenu pour: {url}")

    result = {
        'word_count': 0,
        'text_html_ratio': 0,
        'top_keywords': [],
        'keyword_density': {},
        'emphasis_tags': 0,
        'content_score': 0,
        'details': [],
        'recommendations': []
    }

    try:
        response = requests.get(
            url,
            headers=config.HTTP_HEADERS,
            timeout=timeout,
            allow_redirects=True
        )
        response.raise_for_status()

        html_size = len(response.content)
        soup = BeautifulSoup(response.content, 'html.parser')

        # Supprimer les scripts et styles
        for script in soup(['script', 'style', 'nav', 'footer', 'header']):
            script.decompose()

        # Extraction du texte
        text = soup.get_text(separator=' ', strip=True)

        # Nettoyage du texte
        text = re.sub(r'\s+', ' ', text)  # Espaces multiples
        text = text.strip()

        text_size = len(text.encode('utf-8'))

        # === Calcul du nombre de mots ===
        words = re.findall(r'\b[a-zA-ZÀ-ÿ]{3,}\b', text.lower())
        result['word_count'] = len(words)

        # === Ratio texte/HTML ===
        if html_size > 0:
            result['text_html_ratio'] = round((text_size / html_size) * 100, 2)

        # === Mots-clés principaux (top 10) ===
        # Filtrer les mots communs (stop words basiques)
        stop_words = {
            'le', 'la', 'les', 'un', 'une', 'des', 'et', 'ou', 'mais',
            'pour', 'par', 'sur', 'dans', 'avec', 'sans', 'sous',
            'the', 'a', 'an', 'and', 'or', 'but', 'for', 'with', 'of', 'to', 'in', 'on',
            'est', 'sont', 'être', 'avoir', 'fait', 'plus', 'tout', 'tous', 'cette', 'cette',
            'vous', 'nous', 'votre', 'notre', 'leur', 'ces', 'son', 'sa', 'ses'
        }

        filtered_words = [w for w in words if w not in stop_words and len(w) > 3]
        word_counts = Counter(filtered_words)
        top_10 = word_counts.most_common(10)

        result['top_keywords'] = [{'word': word, 'count': count} for word, count in top_10]

        # === Densité des mots-clés principaux ===
        if result['word_count'] > 0:
            for keyword_data in result['top_keywords'][:5]:  # Top 5 seulement
                word = keyword_data['word']
                count = keyword_data['count']
                density = round((count / result['word_count']) * 100, 2)
                result['keyword_density'][word] = density

        # === Balises d'emphase ===
        emphasis = soup.find_all(['strong', 'em', 'b', 'i'])
        result['emphasis_tags'] = len(emphasis)

        # === Calcul du score (sur 10) ===
        score = 0
        details = []
        recommendations = []

        # Critère 1 : Nombre de mots (4 points)
        if result['word_count'] >= 1000:
            score += 4
            details.append(f"[OK] Contenu très riche: {result['word_count']} mots")
        elif result['word_count'] >= 500:
            score += 3
            details.append(f"[OK] Contenu suffisant: {result['word_count']} mots")
        elif result['word_count'] >= 300:
            score += 2
            details.append(f"[WARN] Contenu correct: {result['word_count']} mots")
            recommendations.append("Enrichir le contenu (minimum 500 mots recommandé)")
        else:
            score += 1
            details.append(f"[KO] Contenu insuffisant: {result['word_count']} mots")
            recommendations.append("PRIORITAIRE: Ajouter du contenu (minimum 300 mots)")

        # Critère 2 : Ratio texte/HTML (3 points)
        if result['text_html_ratio'] >= 25:
            score += 3
            details.append(f"[OK] Excellent ratio texte/HTML: {result['text_html_ratio']}%")
        elif result['text_html_ratio'] >= 15:
            score += 2
            details.append(f"[OK] Bon ratio texte/HTML: {result['text_html_ratio']}%")
        elif result['text_html_ratio'] >= 10:
            score += 1
            details.append(f"[WARN] Ratio texte/HTML faible: {result['text_html_ratio']}%")
            recommendations.append("Augmenter le contenu textuel vs le code HTML")
        else:
            details.append(f"[KO] Trop de code, peu de texte: {result['text_html_ratio']}%")
            recommendations.append("Réduire le code HTML ou augmenter le contenu")

        # Critère 3 : Densité des mots-clés (2 points)
        keyword_stuffing = any(density > 3 for density in result['keyword_density'].values())
        if keyword_stuffing:
            details.append("[WARN] Suroptimisation détectée (keyword stuffing)")
            recommendations.append("Réduire la répétition excessive de mots-clés")
        elif result['keyword_density']:
            score += 2
            max_density = max(result['keyword_density'].values())
            details.append(f"[OK] Densité de mots-clés correcte (max: {max_density}%)")
        else:
            score += 1
            details.append("[INFO] Pas assez de contenu pour analyser les mots-clés")

        # Critère 4 : Emphase (1 point)
        if result['emphasis_tags'] > 0:
            score += 1
            details.append(f"[OK] Utilisation de balises d'emphase: {result['emphasis_tags']}")
        else:
            details.append("[WARN] Aucune balise d'emphase (strong, em)")
            recommendations.append("Utiliser <strong> et <em> pour mettre en valeur les mots importants")

        result['content_score'] = round(score, 1)
        result['details'] = details
        result['recommendations'] = recommendations

        logger.info(f"Audit du contenu terminé: Score {result['content_score']}/10")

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

    print("=" * 60)
    print("TEST DU MODULE CONTENT AUDIT")
    print("=" * 60)

    test_url = "https://www.python.org/"

    print(f"\nAnalyse de: {test_url}")
    print("-" * 60)

    result = audit_content(test_url)

    print(f"\n[SCORE CONTENU: {result['content_score']}/10]")
    print("-" * 60)

    print(f"\nMétriques:")
    print(f"  Nombre de mots: {result['word_count']}")
    print(f"  Ratio texte/HTML: {result['text_html_ratio']}%")
    print(f"  Balises d'emphase: {result['emphasis_tags']}")

    if result['top_keywords']:
        print(f"\n  Top 5 mots-clés:")
        for kw in result['top_keywords'][:5]:
            density = result['keyword_density'].get(kw['word'], 0)
            print(f"    - {kw['word']}: {kw['count']} fois ({density}%)")

    print(f"\nDétails:")
    for detail in result['details']:
        print(f"  {detail}")

    if result['recommendations']:
        print(f"\nRecommandations:")
        for i, rec in enumerate(result['recommendations'], 1):
            print(f"  {i}. {rec}")

    print("=" * 60)
