"""
Package SEO Tools - Outils d'audit SEO et Marketing professionnels.

Ce package fournit des outils complets pour l'analyse SEO et l'identification
de leviers marketing actionnables. Il inclut des modules pour l'extraction d'emails,
la detection de reseaux sociaux, le calcul de scores SEO, l'analyse de performance,
du contenu, des metadonnees et la generation d'insights marketing.

Modules disponibles:
- email_finder: Extraction des adresses email
- social_checker: Detection des reseaux sociaux
- seo_score: Calcul du score SEO (10 criteres)
- teck_stack: Detection des technologies utilisees
- performance_audit: Analyse Core Web Vitals et performances
- content_audit: Analyse qualite et quantite du contenu
- metadata_audit: Metadonnees avancees (Schema.org, Open Graph, Sitemap)
- marketing_insights: Generation de leviers marketing actionnables
- config: Configuration centralisee
- utils: Fonctions utilitaires

Usage basique:
    from seo_tools.email_finder import find_emails
    from seo_tools.social_checker import check_social
    from seo_tools.seo_score import audit_seo
    from seo_tools.teck_stack import detect_tech

Usage avance (audits complets):
    from seo_tools.performance_audit import audit_performance
    from seo_tools.content_audit import audit_content
    from seo_tools.metadata_audit import audit_metadata
    from seo_tools.marketing_insights import generate_marketing_insights

Version: 2.1.0 - Marketing Insights Edition
Auteur: SEO Tools Team
Date: 2026-01
"""

__version__ = '2.1.0'
__author__ = 'SEO Tools Team'
__email__ = 'contact@seotools.example'

# Import des fonctions principales
from .email_finder import find_emails
from .social_checker import check_social
from .seo_score import audit_seo
from .teck_stack import detect_tech
from .config import config

# Import des nouveaux modules d'audit
from .performance_audit import audit_performance
from .content_audit import audit_content
from .metadata_audit import audit_metadata

# Import du module d'insights marketing
from .marketing_insights import generate_marketing_insights

# Liste des exports publics
__all__ = [
    # Audits de base
    'find_emails',
    'check_social',
    'audit_seo',
    'detect_tech',
    # Audits avances
    'audit_performance',
    'audit_content',
    'audit_metadata',
    # Marketing
    'generate_marketing_insights',
    # Configuration
    'config'
]
