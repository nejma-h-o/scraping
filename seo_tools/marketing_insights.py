"""
Module Marketing Insights - Synthèse et identification des leviers marketing.

Ce module analyse tous les résultats d'audit pour identifier:
- Les leviers marketing prioritaires
- Les opportunités d'amélioration
- Les forces et faiblesses du site
- Les recommandations actionnables par ordre de priorité
- Le positionnement digital global

Usage:
    from seo_tools.marketing_insights import generate_marketing_insights

    # Résultats de tous les audits
    all_results = {
        'url': 'https://example.com',
        'seo_score': 7.5,
        'performance_score': 6.0,
        'content_score': 8.5,
        # ... autres scores
    }

    insights = generate_marketing_insights(all_results)
    print(insights['marketing_summary'])
"""

import logging
from datetime import datetime

logger = logging.getLogger('seo_tools.marketing_insights')


def generate_marketing_insights(audit_results):
    """
    Génère une analyse marketing complète depuis les résultats d'audit.

    Analyse les données collectées pour identifier:
    1. Maturité digitale globale
    2. Leviers marketing prioritaires (quick wins)
    3. Investissements stratégiques long terme
    4. Opportunités de conversion
    5. Positionnement concurrentiel

    Args:
        audit_results (dict): Dictionnaire contenant tous les résultats d'audit
            Clés attendues:
            - url, emails, social, tech
            - seo_score, seo_details
            - performance_score, performance_details
            - content_score, content_details
            - metadata_score, metadata_details
            - (autres audits optionnels)

    Returns:
        dict: {
            'marketing_summary': str,           # Résumé exécutif
            'digital_maturity': str,            # Niveau de maturité (Faible/Moyen/Élevé)
            'overall_score': float,             # Score global sur 10
            'strengths': list,                  # Points forts
            'weaknesses': list,                 # Points faibles
            'quick_wins': list,                 # Actions rapides (0-1 mois)
            'mid_term_actions': list,           # Actions moyen terme (1-3 mois)
            'long_term_strategy': list,         # Stratégie long terme (3-12 mois)
            'conversion_opportunities': list,   # Opportunités de conversion
            'competitive_advantages': list,     # Avantages compétitifs
            'missing_channels': list,           # Canaux marketing manquants
            'roi_potential': str,               # Potentiel ROI (Faible/Moyen/Élevé)
        }
    """
    logger.info(f"Génération des insights marketing pour: {audit_results.get('url', 'URL inconnue')}")

    url = audit_results.get('url', 'N/A')

    # === Extraction des scores ===
    seo_score = audit_results.get('seo_score', 0)
    performance_score = audit_results.get('performance_score', 0)
    content_score = audit_results.get('content_score', 0)
    metadata_score = audit_results.get('metadata_score', 0)

    # Calcul du score global (moyenne pondérée)
    # SEO et contenu sont plus importants pour le marketing
    scores = []
    weights = []

    if seo_score > 0:
        scores.append(seo_score)
        weights.append(3)  # Poids 3x pour SEO

    if content_score > 0:
        scores.append(content_score)
        weights.append(3)  # Poids 3x pour contenu

    if performance_score > 0:
        scores.append(performance_score)
        weights.append(2)  # Poids 2x pour performance

    if metadata_score > 0:
        scores.append(metadata_score)
        weights.append(2)  # Poids 2x pour metadata

    if scores:
        overall_score = round(sum(s * w for s, w in zip(scores, weights)) / sum(weights), 1)
    else:
        overall_score = 0

    # === Détermination de la maturité digitale ===
    if overall_score >= 8:
        digital_maturity = "Élevée"
        maturity_desc = "Leader digital avec une présence en ligne mature et optimisée"
    elif overall_score >= 6:
        digital_maturity = "Moyenne"
        maturity_desc = "Présence digitale correcte avec des opportunités d'amélioration significatives"
    elif overall_score >= 4:
        digital_maturity = "En développement"
        maturity_desc = "Fondations digitales présentes mais nécessitant des améliorations importantes"
    else:
        digital_maturity = "Faible"
        maturity_desc = "Présence digitale à restructurer avec des lacunes critiques"

    # === Analyse des forces ===
    strengths = []

    if seo_score >= 8:
        strengths.append("Excellent référencement naturel (SEO solide)")
    if performance_score >= 8:
        strengths.append("Site très performant (expérience utilisateur optimale)")
    if content_score >= 8:
        strengths.append("Contenu riche et de qualité (bon pour l'engagement)")
    if metadata_score >= 8:
        strengths.append("Métadonnées complètes (optimisation réseaux sociaux)")

    # Analyse des canaux
    emails = audit_results.get('emails', 'Aucun')
    if emails and emails != 'Aucun':
        strengths.append(f"Contact disponible ({emails}) - facilite la génération de leads")

    social = audit_results.get('social', 'Aucun')
    if social and social != 'Aucun':
        social_count = len(social.split(','))
        if social_count >= 3:
            strengths.append(f"Forte présence réseaux sociaux ({social_count} plateformes)")

    tech = audit_results.get('tech', 'Aucune')
    if tech and 'WordPress' in tech:
        strengths.append("CMS populaire (facilité de gestion de contenu)")

    if not strengths:
        strengths.append("Opportunité de se différencier en améliorant le digital")

    # === Analyse des faiblesses ===
    weaknesses = []

    if seo_score < 5:
        weaknesses.append("SEO insuffisant - visibilité organique limitée sur Google")
    if performance_score < 5:
        weaknesses.append("Performance faible - risque d'abandon utilisateur élevé")
    if content_score < 5:
        weaknesses.append("Contenu pauvre - difficulté à engager et convertir")
    if metadata_score < 5:
        weaknesses.append("Métadonnées manquantes - mauvais partage sur réseaux sociaux")

    if not emails or emails == 'Aucun':
        weaknesses.append("Aucun email visible - frein à la génération de leads")

    if not social or social == 'Aucun':
        weaknesses.append("Absence sur réseaux sociaux - canal d'acquisition manquant")

    # === Quick Wins (actions rapides, 0-1 mois) ===
    quick_wins = []

    # Recommandations depuis les détails d'audit
    seo_recs = audit_results.get('seo_recommendations', [])
    perf_recs = audit_results.get('performance_recommendations', [])
    content_recs = audit_results.get('content_recommendations', [])
    metadata_recs = audit_results.get('metadata_recommendations', [])

    all_recs = seo_recs + perf_recs + content_recs + metadata_recs

    # Identifier les quick wins (actions PRIORITAIRES ou faciles)
    for rec in all_recs:
        if 'PRIORITAIRE' in rec.upper() or any(word in rec.lower() for word in ['ajouter', 'activer', 'créer']):
            if rec not in quick_wins:
                quick_wins.append(f"✓ {rec}")

    # Quick wins marketing spécifiques
    if not emails or emails == 'Aucun':
        quick_wins.insert(0, "✓ Ajouter un email de contact visible pour capter des leads")

    if metadata_score < 5:
        quick_wins.insert(0, "✓ Ajouter Open Graph pour optimiser partage réseaux sociaux")

    if not quick_wins:
        quick_wins.append("✓ Maintenir l'excellence actuelle et surveiller la concurrence")

    # === Actions moyen terme (1-3 mois) ===
    mid_term_actions = []

    if content_score < 7:
        mid_term_actions.append("📝 Créer un blog avec 10-20 articles optimisés SEO (inbound marketing)")

    if not social or len(social.split(',')) < 3:
        mid_term_actions.append("📱 Développer la présence sur 3 réseaux sociaux clés (Facebook, LinkedIn, Instagram)")

    if seo_score < 7:
        mid_term_actions.append("🔍 Mener une étude de mots-clés et optimiser 10-15 pages prioritaires")

    if performance_score < 7:
        mid_term_actions.append("⚡ Optimiser les performances (compression images, CDN, cache)")

    mid_term_actions.append("📊 Mettre en place Google Analytics et Search Console pour mesurer ROI")
    mid_term_actions.append("🎯 Créer des landing pages dédiées par segment client")

    # === Stratégie long terme (3-12 mois) ===
    long_term_strategy = []

    long_term_strategy.append("🚀 Stratégie de contenu régulière (2-4 articles/mois)")
    long_term_strategy.append("💰 Mettre en place des campagnes Google Ads ciblées")

    if not social or social == 'Aucun':
        long_term_strategy.append("🌐 Développer une communauté active sur réseaux sociaux")

    long_term_strategy.append("📧 Lancer des campagnes d'email marketing (newsletter, nurturing)")
    long_term_strategy.append("🤝 Développer des partenariats et backlinks de qualité (SEO off-page)")
    long_term_strategy.append("🎨 A/B testing sur landing pages pour optimiser conversion")
    long_term_strategy.append("📱 Envisager une app mobile ou PWA si pertinent")

    # === Opportunités de conversion ===
    conversion_opportunities = []

    if emails and emails != 'Aucun':
        conversion_opportunities.append("✉️ Email visible - optimiser avec CTA claire (ex: 'Demandez un devis')")
    else:
        conversion_opportunities.append("📞 Ajouter formulaire de contact/chat pour capter des leads")

    if content_score >= 6:
        conversion_opportunities.append("📝 Contenu existant - ajouter des CTA dans les articles (ebook, démo)")

    conversion_opportunities.append("🎁 Créer des lead magnets (guides gratuits, études de cas)")
    conversion_opportunities.append("💬 Ajouter chatbot ou live chat pour assistance instantanée")

    if social and social != 'Aucun':
        conversion_opportunities.append(f"🔗 Réseaux sociaux ({social}) - créer des campagnes de retargeting")

    # === Avantages compétitifs potentiels ===
    competitive_advantages = []

    if overall_score >= 7:
        competitive_advantages.append("💪 Site mieux optimisé que la moyenne du secteur")

    if performance_score >= 7:
        competitive_advantages.append("⚡ Expérience utilisateur rapide - avantage sur concurrents lents")

    if content_score >= 7:
        competitive_advantages.append("📚 Contenu riche - positionnement expert dans le domaine")

    if metadata_score >= 7:
        competitive_advantages.append("🎯 Bon partage social - visibilité organique accrue")

    tech_analysis = audit_results.get('tech', '')
    if 'WordPress' in tech_analysis:
        competitive_advantages.append("🔧 CMS flexible - capacité d'évolution rapide")

    if not competitive_advantages:
        competitive_advantages.append("🎯 Opportunité de se positionner comme leader digital du secteur")

    # === Canaux marketing manquants ===
    missing_channels = []

    if not social or social == 'Aucun':
        missing_channels.append("📱 Réseaux sociaux (Facebook, LinkedIn, Instagram)")
    else:
        social_list = social.split(',')
        all_major = {'Facebook', 'LinkedIn', 'Instagram', 'X/Twitter', 'YouTube'}
        present = set(social_list)
        missing_social = all_major - present
        if missing_social:
            missing_channels.append(f"📱 Réseaux sociaux manquants: {', '.join(missing_social)}")

    if not emails or emails == 'Aucun':
        missing_channels.append("✉️ Email marketing (aucun email visible)")

    missing_channels.append("💰 Publicité payante (Google Ads, Facebook Ads)")
    missing_channels.append("🎥 Marketing vidéo (YouTube, TikTok)")
    missing_channels.append("🎙️ Podcast ou webinaires (positionnement expert)")

    # === Potentiel ROI ===
    if overall_score < 5:
        roi_potential = "Élevé"
        roi_desc = "Nombreuses optimisations possibles avec impact rapide sur les conversions"
    elif overall_score < 7:
        roi_potential = "Moyen"
        roi_desc = "Améliorations ciblées peuvent doubler le trafic organique"
    else:
        roi_potential = "Optimisation"
        roi_desc = "Affiner et maintenir l'excellence pour défendre la position de leader"

    # === Résumé exécutif marketing ===
    marketing_summary = f"""
╔══════════════════════════════════════════════════════════════════════╗
║         ANALYSE MARKETING DIGITALE - {datetime.now().strftime('%d/%m/%Y')}                    ║
╚══════════════════════════════════════════════════════════════════════╝

🌐 URL ANALYSÉE: {url}

📊 DIAGNOSTIC GLOBAL
├─ Score digital global: {overall_score}/10
├─ Maturité digitale: {digital_maturity}
├─ Potentiel ROI: {roi_potential}
└─ {maturity_desc}

💪 FORCES IDENTIFIÉES ({len(strengths)})
{chr(10).join('   ✓ ' + s for s in strengths[:5])}

⚠️  POINTS D'AMÉLIORATION ({len(weaknesses)})
{chr(10).join('   ✗ ' + w for w in weaknesses[:5])}

🎯 TOP 3 LEVIERS MARKETING PRIORITAIRES
   1. {quick_wins[0] if quick_wins else 'Analyse approfondie nécessaire'}
   2. {quick_wins[1] if len(quick_wins) > 1 else 'Optimisation continue'}
   3. {quick_wins[2] if len(quick_wins) > 2 else 'Veille concurrentielle'}

💡 STRATÉGIE RECOMMANDÉE
   Court terme (0-1 mois): {len(quick_wins)} actions rapides identifiées
   Moyen terme (1-3 mois): Développement contenu + réseaux sociaux
   Long terme (3-12 mois): Stratégie inbound marketing complète

📈 PROJECTION D'IMPACT
   Trafic organique: +{50 if overall_score < 5 else 30 if overall_score < 7 else 15}% estimé sous 6 mois
   Génération de leads: {roi_desc}
   Positionnement: {digital_maturity.upper()}

═══════════════════════════════════════════════════════════════════════
"""

    # === Construction du résultat final ===
    insights = {
        'marketing_summary': marketing_summary,
        'digital_maturity': digital_maturity,
        'overall_score': overall_score,
        'strengths': strengths,
        'weaknesses': weaknesses,
        'quick_wins': quick_wins[:10],  # Top 10
        'mid_term_actions': mid_term_actions,
        'long_term_strategy': long_term_strategy,
        'conversion_opportunities': conversion_opportunities,
        'competitive_advantages': competitive_advantages,
        'missing_channels': missing_channels,
        'roi_potential': roi_potential
    }

    logger.info(f"Insights marketing générés: Score global {overall_score}/10, "
                f"Maturité {digital_maturity}, ROI potentiel {roi_potential}")

    return insights


if __name__ == "__main__":
    # Test avec des données exemple
    test_results = {
        'url': 'https://example.com',
        'emails': 'contact@example.com',
        'social': 'Facebook,LinkedIn',
        'tech': 'WordPress,PHP',
        'seo_score': 6.5,
        'seo_recommendations': ['Ajouter balise canonical', 'PRIORITAIRE: Optimiser meta descriptions'],
        'performance_score': 5.0,
        'performance_recommendations': ['PRIORITAIRE: Activer compression GZIP'],
        'content_score': 7.5,
        'content_recommendations': ['Enrichir contenu (500+ mots)'],
        'metadata_score': 4.0,
        'metadata_recommendations': ['PRIORITAIRE: Créer sitemap.xml', 'Ajouter Open Graph']
    }

    insights = generate_marketing_insights(test_results)

    print(insights['marketing_summary'])

    print("\n🚀 QUICK WINS:")
    for qw in insights['quick_wins']:
        print(f"  {qw}")

    print(f"\n💰 OPPORTUNITÉS DE CONVERSION:")
    for opp in insights['conversion_opportunities'][:3]:
        print(f"  {opp}")
