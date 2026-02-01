# -*- coding: utf-8 -*-
"""
SEO Tools - Application principale d'audit SEO et Marketing

Cette application permet d'analyser des sites web selon plusieurs criteres :
- Extraction des emails de contact
- Detection des reseaux sociaux
- Calcul du score SEO (sur 10 criteres)
- Detection des technologies utilisees
- Audit de performance (Core Web Vitals)
- Analyse du contenu (qualite, mots-cles)
- Metadonnees avancees (Schema.org, Open Graph, Sitemap)
- GENERATION DE LEVIERS MARKETING ACTIONNABLES

L'application peut fonctionner en mode :
- Interactif : analyse un site a la fois avec affichage detaille
- Batch : analyse plusieurs sites depuis un fichier CSV avec export
- Full audit : analyse complete avec insights marketing

Usage:
    # Mode interactif
    python main.py

    # Audit complet avec insights marketing
    python main.py --url https://example.com --full-audit

    # Mode batch avec fichier CSV
    python main.py --file sites.csv --output resultats.csv

    # Mode verbose avec logs detailles
    python main.py --verbose
"""

import sys
import argparse
import logging
from pathlib import Path
from datetime import datetime
import json
import pandas as pd
import numpy as np


# Import des modules SEO Tools - Audits de base
from seo_tools.config import config
from seo_tools.utils import setup_logging, validate_url
from seo_tools.email_finder import find_emails
from seo_tools.social_checker import check_social
from seo_tools.seo_score import audit_seo
from seo_tools.teck_stack import detect_tech

from seo_tools.performance_audit import audit_performance
from seo_tools.content_audit import audit_content
from seo_tools.metadata_audit import audit_metadata

# Import du module d'insights marketing
from seo_tools.marketing_insights import generate_marketing_insights

# Import des librairies tierces pour l'interface et l'export
try:
    from colorama import init, Fore, Style
    from tqdm import tqdm
    import pandas as pd

    # Initialisation de colorama pour Windows
    init(autoreset=True)
    COLORAMA_AVAILABLE = True
except ImportError:
    COLORAMA_AVAILABLE = False
    if '--json' not in sys.argv:
        print("AVERTISSEMENT: colorama, tqdm ou pandas non installes.")
        print("Installez-les avec: pip install -r requirements.txt")

# Configuration du logger principal
logger = None


# ============================================================================
# FONCTIONS D'AFFICHAGE
# ============================================================================

def print_header():
    """Affiche le header stylisé de l'application."""
    if COLORAMA_AVAILABLE:
        print(f"\n{Fore.CYAN}{'=' * 70}")
        print(f"{Fore.CYAN}{'SEO TOOLS - AUDIT SEO & MARKETING':^70}")
        print(f"{Fore.CYAN}{'Version 2.1.0 - Marketing Insights Edition':^70}")
        print(f"{Fore.CYAN}{'=' * 70}{Style.RESET_ALL}\n")
    else:
        print("\n" + "=" * 70)
        print("SEO TOOLS - AUDIT SEO & MARKETING".center(70))
        print("Marketing Insights".center(70))
        print("=" * 70 + "\n")


def print_section(title):
    """
    Affiche un titre de section formate.

    Args:
        title (str): Titre de la section
    """
    if COLORAMA_AVAILABLE:
        print(f"\n{Fore.YELLOW}▶ {title}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}{'-' * (len(title) + 2)}{Style.RESET_ALL}")
    else:
        print(f"\n▶ {title}")
        print("-" * (len(title) + 2))


def print_result(label, value, status="info"):
    """
    Affiche un resultat formate avec couleur selon le status.

    Args:
        label (str): Label du resultat
        value (str): Valeur du resultat
        status (str): Type de status ('success', 'warning', 'error', 'info')
    """
    # Mapping des status vers les couleurs
    colors = {
        'success': Fore.GREEN if COLORAMA_AVAILABLE else '',
        'warning': Fore.YELLOW if COLORAMA_AVAILABLE else '',
        'error': Fore.RED if COLORAMA_AVAILABLE else '',
        'info': Fore.CYAN if COLORAMA_AVAILABLE else ''
    }

    color = colors.get(status, '')
    reset = Style.RESET_ALL if COLORAMA_AVAILABLE else ''

    print(f"  {color}{label:.<40} {value}{reset}")


# ============================================================================
# FONCTION PRINCIPALE D'AUDIT
# ============================================================================

def analyze_single_site(url, verbose=False, full_audit=False, output_json=False):
    """
    Analyse complete d'un seul site web.

    Execute tous les modules d'analyse sur le site fourni et affiche
    les resultats de maniere formatee dans la console.

    Args:
        url (str): URL du site a analyser
        verbose (bool): Si True, affiche des logs detailles
        full_audit (bool): Si True, execute TOUS les audits + insights marketing
        output_json (bool): Si True, sortie JSON pur pour n8n, sans affichage console

    Returns:
        dict: Dictionnaire contenant tous les resultats de l'analyse
              Retourne None si l'URL est invalide
    """
    # Validation de l'URL
    is_valid, url_or_error = validate_url(url)
    if not is_valid:
        if output_json:
            error_json = {
                "url": url,
                "error": url_or_error,
                "score": 0,
                "success": False
            }
            print(json.dumps(error_json))
        else:
            if COLORAMA_AVAILABLE:
                print(f"\n{Fore.RED}✗ URL invalide: {url_or_error}{Style.RESET_ALL}")
            else:
                print(f"\n✗ URL invalide: {url_or_error}")
        return None

    url = url_or_error  # URL normalisee

    # Affichage du site en cours d'analyse (si pas JSON)
    if not output_json:
        if COLORAMA_AVAILABLE:
            print(f"\n{Fore.CYAN}{'=' * 70}")
            print(f"{Fore.CYAN}Analyse de : {Fore.WHITE}{url}{Style.RESET_ALL}")
            if full_audit:
                print(f"{Fore.MAGENTA}Mode: AUDIT COMPLET + INSIGHTS MARKETING{Style.RESET_ALL}")
            print(f"{Fore.CYAN}{'=' * 70}{Style.RESET_ALL}")
        else:
            print(f"\n{'=' * 70}")
            print(f"Analyse de : {url}")
            if full_audit:
                print("Mode: AUDIT COMPLET + INSIGHTS MARKETING")
            print("=" * 70)

    # Preparation du dictionnaire de resultats
    results = {'url': url}

    # === MODULE 1 : Extraction des emails ===
    if not output_json:
        print_section("1. Extraction des emails")
    
    # Deep search actif par defaut
    emails = find_emails(url, deep_search=True)
    results['emails'] = emails
    
    if not output_json:
        print_result("Emails trouves", emails, "info")

    # === MODULE 2 : Detection des reseaux sociaux ===
    if not output_json:
        print_section("2. Detection des reseaux sociaux")
    social = check_social(url)
    results['social'] = social
    if not output_json:
        print_result("Reseaux sociaux", social, "info")

    # === MODULE 3 : Audit SEO ===
    if not output_json:
        print_section("3. Audit SEO (10 criteres)")
        
    # Unpack avec status code
    seo_score, seo_details, http_status = audit_seo(url)
    
    results['seo_score'] = seo_score
    results['seo_details'] = seo_details
    results['http_code'] = http_status

    # Extraction des recommandations SEO
    seo_recommendations = [d for d in seo_details if d.startswith('[KO]') or d.startswith('[WARN]')]
    results['seo_recommendations'] = seo_recommendations

    # Determination du status selon le score
    if seo_score >= 8:
        score_status = "success"
    elif seo_score >= 5:
        score_status = "warning"
    else:
        score_status = "error"

    if not output_json:
        print_result("Score SEO", f"{seo_score}/10", score_status)
        
        # Affichage du code HTTP pour toutes les analyses
        status_code_type = "success" if http_status == 200 else "error"
        print_result("HTTP Status", str(http_status), status_code_type)
             
        # Affichage des details de l'audit SEO
        if seo_details:
            print("\n  Details de l'audit :")
            for detail in seo_details[:5]:  # Top 5 pour ne pas surcharger
                # Coloration selon le prefixe [OK], [WARN], [KO]
                if detail.startswith('[OK]'):
                    color = Fore.GREEN if COLORAMA_AVAILABLE else ''
                elif detail.startswith('[WARN]'):
                    color = Fore.YELLOW if COLORAMA_AVAILABLE else ''
                elif detail.startswith('[KO]'):
                    color = Fore.RED if COLORAMA_AVAILABLE else ''
                else:
                    color = Fore.CYAN if COLORAMA_AVAILABLE else ''

                reset = Style.RESET_ALL if COLORAMA_AVAILABLE else ''
                print(f"    {color}{detail}{reset}")

            if len(seo_details) > 5:
                print(f"    ... et {len(seo_details) - 5} autre(s) critere(s)")

    # === MODULE 4 : Detection des technologies ===
    if not output_json:
        print_section("4. Detection des technologies")
    tech = detect_tech(url)
    results['tech'] = tech
    if not output_json:
        print_result("Technologies", tech, "info")

    # === AUDITS AVANCES (si full_audit active) ===
    if full_audit:
        # === MODULE 5 : Audit de performance ===
        if not output_json:
            print_section("5. Audit de performance (Core Web Vitals)")
        perf_result = audit_performance(url)
        results['performance_score'] = perf_result['performance_score']
        results['performance_details'] = perf_result['details']
        results['performance_recommendations'] = perf_result['recommendations']

        if not output_json:
            perf_status = "success" if perf_result['performance_score'] >= 7 else "warning" if perf_result['performance_score'] >= 5 else "error"
            print_result("Score Performance", f"{perf_result['performance_score']}/10", perf_status)
            print_result("Temps de chargement", f"{perf_result['load_time']}s", "info")
            print_result("Taille de page", f"{perf_result['page_size_kb']}KB", "info")
            print_result("Compression", perf_result['compression'], "info")

        # === MODULE 6 : Audit du contenu ===
        if not output_json:
            print_section("6. Analyse du contenu")
        content_result = audit_content(url)
        results['content_score'] = content_result['content_score']
        results['content_details'] = content_result['details']
        results['content_recommendations'] = content_result['recommendations']

        if not output_json:
            content_status = "success" if content_result['content_score'] >= 7 else "warning" if content_result['content_score'] >= 5 else "error"
            print_result("Score Contenu", f"{content_result['content_score']}/10", content_status)
            print_result("Nombre de mots", str(content_result['word_count']), "info")
            print_result("Ratio texte/HTML", f"{content_result['text_html_ratio']}%", "info")

            if content_result['top_keywords']:
                top_3 = content_result['top_keywords'][:3]
                keywords_str = ", ".join([f"{kw['word']}({kw['count']})" for kw in top_3])
                print_result("Top mots-cles", keywords_str, "info")

        # === MODULE 7 : Audit des metadonnees ===
        if not output_json:
            print_section("7. Metadonnees avancees")
        metadata_result = audit_metadata(url)
        results['metadata_score'] = metadata_result['metadata_score']
        results['metadata_details'] = metadata_result['details']
        results['metadata_recommendations'] = metadata_result['recommendations']

        if not output_json:
            metadata_status = "success" if metadata_result['metadata_score'] >= 7 else "warning" if metadata_result['metadata_score'] >= 5 else "error"
            print_result("Score Metadonnees", f"{metadata_result['metadata_score']}/10", metadata_status)
            print_result("Schema.org", ", ".join(metadata_result['schema_org']) if metadata_result['schema_org'] else "Aucun", "info")
            print_result("Open Graph", f"{len(metadata_result['open_graph'])} balises", "info")
            print_result("Sitemap.xml", "Oui" if metadata_result['sitemap'] else "Non", "success" if metadata_result['sitemap'] else "error")

        # === MODULE 8 : INSIGHTS MARKETING ===
        if not output_json:
            print_section("8. INSIGHTS MARKETING - LEVIERS ACTIONNABLES")

        # Generation des insights
        insights = generate_marketing_insights(results)
        results['marketing_insights'] = insights

        if not output_json:
            # Affichage du résumé marketing
            if COLORAMA_AVAILABLE:
                print(f"{Fore.MAGENTA}{insights['marketing_summary']}{Style.RESET_ALL}")
            else:
                print(insights['marketing_summary'])

            # Quick Wins
            print(f"\n{Fore.GREEN if COLORAMA_AVAILABLE else ''}🚀 QUICK WINS (Actions prioritaires):{Style.RESET_ALL if COLORAMA_AVAILABLE else ''}")
            for i, qw in enumerate(insights['quick_wins'][:5], 1):
                print(f"  {i}. {qw}")

            # Opportunités de conversion
            print(f"\n{Fore.YELLOW if COLORAMA_AVAILABLE else ''}💰 OPPORTUNITES DE CONVERSION:{Style.RESET_ALL if COLORAMA_AVAILABLE else ''}")
            for i, opp in enumerate(insights['conversion_opportunities'][:3], 1):
                print(f"  {i}. {opp}")

    # Ligne de separation finale
    if not output_json:
        if COLORAMA_AVAILABLE:
            print(f"\n{Fore.CYAN}{'=' * 70}{Style.RESET_ALL}\n")
        else:
            print(f"\n{'=' * 70}\n")
            
    # === SORTIE JSON (n8n mode) ===
    if output_json:
        # Construction du JSON structure
        
        # Parsing des emails
        emails_list = []
        if isinstance(emails, str) and emails != "Aucun":
            emails_list = [e.strip() for e in emails.split(',')]
            
        # Parsing des technologies
        tech_list = []
        if isinstance(tech, str) and tech != "Aucune":
            tech_list = [t.strip() for t in tech.split(',')]
            
        # Parsing des indicateurs SEO (boolean flags)
        seo_dets = " ".join(seo_details) if seo_details else ""
        
        # Extraction intelligente des problemes (Issues)
        issues = []
        for d in seo_details:
            if d.startswith('[KO]') or d.startswith('[WARN]'):
                issues.append(d.replace('[KO]', '').replace('[WARN]', '').strip())
                
        # Flags booleens pour le routing (Switch nodes)
        # On considere present si ce n'est pas KO (donc OK ou WARN)
        n8n_output = {
            "url": url,
            "score": results.get('seo_score', 0),
            "http_code": results.get('http_code', 200),
            "issues": issues, # Liste simple pour l'email
            
        # Flags booleens basés sur l'absence d'erreurs KO
        "has_title": not any("Aucune balise <title>" in d for d in seo_details),
        "has_meta_description": not any("Aucune meta description" in d for d in seo_details),
        "has_h1": not any("Aucun H1" in d for d in seo_details),
        "has_viewport": not any("Pas de viewport" in d for d in seo_details),
        "has_https": not any("Site en HTTP" in d for d in seo_details),
        "has_open_graph": not any("Aucune balise Open Graph" in d for d in seo_details),
        
        # Donnees enrichies
        "tech": tech_list,
        "emails_found": emails_list,
        "social_links": results.get('social', {}),
        
        # Hints
        "contact_hint": f"Found {len(emails_list)} emails" if emails_list else "No email on home or contact pages, try manual check",
        "success": True
        }

        # DEBUG: Ecrire les issues dans un fichier pour verification
        try:
            with open('debug_issues.txt', 'w', encoding='utf-8') as f:
                f.write(f"Score: {results.get('seo_score', 0)}\n")
                f.write("Issues:\n")
                for issue in issues:
                    f.write(f"- {issue}\n")
                f.write("\nDetails:\n")
                for det in seo_details:
                     f.write(f"{det}\n")
        except:
            pass
        
        # Output JSON only
        print(json.dumps(n8n_output, ensure_ascii=False))

    return results


# ============================================================================
# MODE BATCH (FICHIER CSV)
# ============================================================================

def analyze_batch_sites(input_file, output_file=None):
    """
    Analyse plusieurs sites depuis un fichier CSV.

    Le fichier CSV doit contenir une colonne 'url' avec les sites a analyser.
    Les resultats sont exportes dans un nouveau fichier CSV.

    Args:
        input_file (str): Chemin vers le fichier CSV d'entree
        output_file (str, optional): Chemin vers le fichier CSV de sortie.
                                      Si None, genere automatiquement

    Returns:
        bool: True si l'analyse s'est deroulee avec succes, False sinon
    """
    # Verification de l'existence du fichier d'entree
    input_path = Path(input_file)
    if not input_path.exists():
        logger.error(f"Fichier introuvable: {input_file}")
        print(f"Erreur: Le fichier {input_file} n'existe pas.")
        return False

    # Generation automatique du nom de fichier de sortie si necessaire
    if output_file is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = config.get_export_path(f"audit_seo_{timestamp}.csv")

    logger.info(f"Demarrage de l'analyse batch depuis: {input_file}")

    try:
        # Lecture du fichier CSV
        df = pd.read_csv(input_file)

        # Verification de la presence de la colonne 'url'
        if 'url' not in df.columns:
            logger.error("Le fichier CSV doit contenir une colonne 'url'")
            print("Erreur: Le fichier CSV doit contenir une colonne 'url'")
            return False

        urls = df['url'].dropna().tolist()
        total = len(urls)

        print(f"\nAnalyse de {total} site(s)...\n")

        # Liste pour stocker les resultats
        all_results = []

        # Barre de progression si tqdm disponible
        if COLORAMA_AVAILABLE:
            urls_iter = tqdm(urls, desc="Progression", unit="site")
        else:
            urls_iter = urls

        # Analyse de chaque site
        for i, url in enumerate(urls_iter, 1):
            if not COLORAMA_AVAILABLE:
                print(f"[{i}/{total}] Analyse de {url}...")

            result = analyze_single_site(url, verbose=False)

            if result:
                # Conversion de seo_details en string pour export CSV
                if 'seo_details' in result:
                    result['seo_details'] = ' | '.join(result['seo_details'])
                all_results.append(result)

        # Export des resultats en CSV
        if all_results:
            results_df = pd.DataFrame(all_results)
            results_df.to_csv(output_file, index=False, encoding='utf-8-sig')

            logger.info(f"Resultats exportes vers: {output_file}")
            print(f"\n✓ Analyse terminee ! Resultats exportes vers : {output_file}")
            return True
        else:
            logger.warning("Aucun resultat a exporter")
            print("\nAucun site n'a pu etre analyse avec succes.")
            return False

    except Exception as e:
        logger.error(f"Erreur lors de l'analyse batch: {e}", exc_info=True)
        print(f"\nErreur: {e}")
        return False


# ============================================================================
# MODE INTERACTIF
# ============================================================================

def interactive_mode():
    """
    Mode interactif permettant d'analyser des sites un par un.

    L'utilisateur peut saisir des URLs successives et obtenir des analyses
    detaillees. Tapez 'quit' ou 'exit' pour quitter.
    """
    print_header()

    if COLORAMA_AVAILABLE:
        print(f"{Fore.GREEN}Mode interactif active{Style.RESET_ALL}")
    else:
        print("Mode interactif active")

    print("\nSaisissez une URL pour l'analyser (ou 'quit' pour quitter)\n")

    while True:
        try:
            # Saisie de l'URL
            if COLORAMA_AVAILABLE:
                url_input = input(f"{Fore.CYAN}URL > {Style.RESET_ALL}").strip()
            else:
                url_input = input("URL > ").strip()

            # Commandes de sortie
            if url_input.lower() in ['quit', 'exit', 'q']:
                if COLORAMA_AVAILABLE:
                    print(f"\n{Fore.GREEN}Au revoir !{Style.RESET_ALL}\n")
                else:
                    print("\nAu revoir !\n")
                break

            # Ignorer les lignes vides
            if not url_input:
                continue

            # Analyse du site
            analyze_single_site(url_input, verbose=False)

        except KeyboardInterrupt:
            print("\n\nInterruption utilisateur. Au revoir !\n")
            break
        except Exception as e:
            logger.error(f"Erreur dans le mode interactif: {e}", exc_info=True)
            print(f"\nErreur: {e}\n")


# ============================================================================
# FONCTION PRINCIPALE
# ============================================================================

def main():
    """
    Point d'entree principal de l'application.

    Parse les arguments de la ligne de commande et lance le mode approprie :
    - Mode interactif si aucun argument
    - Mode batch si --file specifie
    - Mode URL unique si --url specifie
    """
    global logger

    # Configuration du parser d'arguments
    parser = argparse.ArgumentParser(
        description="SEO Tools - Audit SEO et Marketing avec insights actionnables",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples d'utilisation:
  python main.py                                        # Mode interactif
  python main.py --url https://example.com              # Analyse rapide
  python main.py --url https://example.com --full-audit # Audit complet + insights marketing
  python main.py --file sites.csv                       # Analyse batch depuis CSV
  python main.py --file sites.csv --output resultats.csv  # Avec export personnalise
  python main.py --verbose                              # Mode verbeux avec logs detailles
  python main.py --url https://example.com --full-audit --verbose  # Audit complet en mode debug
        """
    )

    parser.add_argument(
        '--url',
        type=str,
        help="URL du site a analyser"
    )

    parser.add_argument(
        '--file',
        type=str,
        help="Fichier CSV contenant les URLs a analyser (colonne 'url' requise)"
    )

    parser.add_argument(
        '--output',
        type=str,
        help="Fichier CSV de sortie pour les resultats (mode batch uniquement)"
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help="Active les logs detailles (niveau DEBUG)"
    )

    parser.add_argument(
        '--full-audit',
        action='store_true',
        help="Active l'audit complet avec performance, contenu, metadata et insights marketing"
    )

    parser.add_argument(
        '--json',
        action='store_true',
        help="Sortie au format JSON structure pour automatisation (n8n)"
    )

    # Parse des arguments
    args = parser.parse_args()

    # Configuration du logging
    # Si mode JSON, on desactive la sortie console pour ne pas polluer le JSON
    logger = setup_logging(verbose=args.verbose, silent_console=args.json)

    # === Mode batch (fichier CSV) ===
    if args.file:
        logger.info("Demarrage en mode batch")
        if not args.json:
            print_header()
        success = analyze_batch_sites(args.file, args.output)
        sys.exit(0 if success else 1)

    # === Mode URL unique ===
    elif args.url:
        logger.info(f"Demarrage en mode URL unique: {args.url}")
        if not args.json:
            print_header()
        
        # En mode JSON, on active implicitement le deep search pour les emails
        result = analyze_single_site(args.url, verbose=args.verbose, full_audit=args.full_audit, output_json=args.json)
        sys.exit(0 if result else 1)

    # === Mode interactif (par defaut) ===
    else:
        logger.info("Demarrage en mode interactif")
        interactive_mode()
        sys.exit(0)


# ============================================================================
# POINT D'ENTREE
# ============================================================================

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\nErreur fatale: {e}")
        if logger:
            logger.critical(f"Erreur fatale: {e}", exc_info=True)
        sys.exit(1)
