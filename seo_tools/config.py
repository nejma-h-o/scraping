"""
Module de configuration centralisee pour SEO Tools.

Ce module charge et gere toutes les configurations de l'application :
- Variables d'environnement depuis le fichier .env
- Parametres par defaut
- Validation de la configuration

Usage:
    from seo_tools.config import config
    timeout = config.DEFAULT_TIMEOUT
"""

import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# Chemin racine du projet
PROJECT_ROOT = Path(__file__).parent.parent

# Chargement du fichier .env s'il existe
load_dotenv(PROJECT_ROOT / '.env')


class Config:
    """
    Classe de configuration centralisee.

    Charge les parametres depuis les variables d'environnement avec des valeurs par defaut.
    Toutes les valeurs sont accessibles comme attributs de classe.
    """

    # Configuration de l'API Tech Stack
    TECH_API_URL = os.getenv('TECH_API_URL', 'https://nej-work.fr/analyze')

    # Configuration des timeouts (en secondes)
    DEFAULT_TIMEOUT = int(os.getenv('DEFAULT_TIMEOUT', '10'))
    API_TIMEOUT = int(os.getenv('API_TIMEOUT', '15'))

    # Configuration du logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO').upper()
    LOG_FILE = os.getenv('LOG_FILE', 'logs/seo_audit.log')

    # Configuration des exports
    EXPORT_DIR = Path(os.getenv('EXPORT_DIR', 'exports'))
    EXPORT_FORMAT = os.getenv('EXPORT_FORMAT', 'csv')

    # User-Agent pour eviter les blocages
    USER_AGENT = os.getenv(
        'USER_AGENT',
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
        '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    )

    # Headers HTTP standards pour toutes les requetes
    HTTP_HEADERS = {
        'User-Agent': USER_AGENT,
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Accept-Language': 'fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Sec-Fetch-User': '?1',
        'Sec-Ch-Ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
        'Sec-Ch-Ua-Mobile': '?0',
        'Sec-Ch-Ua-Platform': '"Windows"'
    }

    # Validation des URLs
    ALLOWED_SCHEMES = ['http', 'https']

    @classmethod
    def setup_directories(cls):
        """
        Cree les dossiers necessaires s'ils n'existent pas.

        Cree les dossiers pour :
        - Les logs
        - Les exports
        """
        # Creation du dossier logs
        log_dir = PROJECT_ROOT / Path(cls.LOG_FILE).parent
        log_dir.mkdir(parents=True, exist_ok=True)

        # Creation du dossier exports
        export_dir = PROJECT_ROOT / cls.EXPORT_DIR
        export_dir.mkdir(parents=True, exist_ok=True)

    @classmethod
    def get_log_path(cls):
        """
        Retourne le chemin absolu du fichier de log.

        Returns:
            Path: Chemin complet vers le fichier de log
        """
        return PROJECT_ROOT / cls.LOG_FILE

    @classmethod
    def get_export_path(cls, filename):
        """
        Retourne le chemin absolu pour un fichier d'export.

        Args:
            filename (str): Nom du fichier d'export

        Returns:
            Path: Chemin complet vers le fichier d'export
        """
        return PROJECT_ROOT / cls.EXPORT_DIR / filename

    @classmethod
    def validate(cls):
        """
        Valide la configuration et affiche les avertissements si necessaire.

        Returns:
            bool: True si la configuration est valide, False sinon
        """
        valid = True

        # Verification des timeouts
        if cls.DEFAULT_TIMEOUT <= 0 or cls.API_TIMEOUT <= 0:
            logging.warning("Les timeouts doivent etre positifs. Utilisation des valeurs par defaut.")
            cls.DEFAULT_TIMEOUT = 10
            cls.API_TIMEOUT = 15
            valid = False

        # Verification du niveau de log
        valid_log_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if cls.LOG_LEVEL not in valid_log_levels:
            logging.warning(f"Niveau de log invalide: {cls.LOG_LEVEL}. Utilisation de INFO.")
            cls.LOG_LEVEL = 'INFO'
            valid = False

        return valid


# Instance globale de configuration accessible partout
config = Config()

# Creation des dossiers necessaires au demarrage
config.setup_directories()

# Validation de la configuration
config.validate()
