# Scraping et audit SEO avec Python

**Projet pedagogique** | **Python 3.13+** | **Niveau : intermediaire**

Ce projet a pour objectif de servir de support pédagogique pour découvrir le **web scraping** avec Python et la structuration d’un projet en **modules**, à travers un **outil d’audit SEO automatisé**.

---

## Table des matieres

1. [Objectifs pedagogiques](#objectifs-pedagogiques)
2. [Prerequis](#prerequis)
3. [Installation pas a pas](#installation-pas-a-pas)
4. [Comprendre la structure du projet](#comprendre-la-structure-du-projet)
5. [Les concepts Python](#les-concepts-python-expliques)
6. [Utiliser une API externe](#utiliser-une-api-externe)
7. [Le Web Scraping](#le-web-scraping-explique)
8. [Les expressions regulieres (Regex)](#les-expressions-regulieres-regex)
9. [Utilisation de l'outil](#utilisation-de-loutil)
10. [Aller plus loin](#aller-plus-loin)

---

## Objectifs pedagogiques

A la fin de ce projet, vous saurez :

- Creer un environnement virtuel Python
- Installer et gerer des dependances avec `pip`
- Faire des requetes HTTP avec la librairie `requests`
- Parser du HTML avec `BeautifulSoup`
- Utiliser des expressions regulieres (regex)
- Appeler une API externe et exploiter sa reponse JSON
- Organiser un projet Python en modules
- Gerer les erreurs proprement avec `try/except`
- Lire des variables de configuration avec `python-dotenv`

---

## Prerequis

### Ce que vous devez connaitre

- Les bases de Python (variables, fonctions, boucles, conditions)
- Savoir ouvrir un terminal / invite de commandes
- Notions de base sur le web (HTML, URLs)

### Logiciels necessaires

- **Python 3.13+** : [Telecharger Python](https://www.python.org/downloads/)
- **Un editeur de code** : VS Code, PyCharm, ou autre
- **Git** (optionnel) : Pour cloner le projet

---

## Installation pas a pas

### Etape 1 : Telecharger le projet

```bash
# Si vous avez Git
git clone <url-du-projet>
cd scraping

# Sinon, telechargez le ZIP et extrayez-le
```

### Etape 2 : Creer un environnement virtuel

Chaque projet Python peut avoir besoin de versions differentes de librairies. L'environnement virtuel isole les dependances de ce projet.

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

**Explication** :

- `python -m venv venv` : Cree un dossier `venv` contenant un Python isole
- `venv\Scripts\activate` : Active l'environnement (vous verrez `(venv)` dans votre terminal)

### Etape 3 : Installer les dependances

```bash
pip install -r requirements.txt
```

**Que contient requirements.txt ?**

```
requests>=2.31.0         # Pour faire des requetes HTTP (GET, POST)
beautifulsoup4>=4.12.0   # Pour parser le HTML et extraire des donnees
python-dotenv>=1.0.0     # Pour lire les variables d'environnement
pandas>=2.0.0            # Pour manipuler des donnees et exporter en CSV
colorama>=0.4.6          # Pour afficher des couleurs dans le terminal
```

### Etape 4 : Configurer le projet

```bash
# Copier le fichier de configuration exemple
copy .env.example .env   # Windows
cp .env.example .env     # Linux/macOS
```

**Pourquoi un fichier .env ?**

Le fichier `.env` stocke des parametres sans les mettre dans le code :

- URLs d'API
- Timeouts
- Chemins de fichiers

Cela permet de changer la configuration sans modifier le code.

### Etape 5 : Tester l'installation

```bash
python main.py --help
```

Vous devriez voir l'aide de l'application s'afficher.

---

## Comprendre la structure du projet

```
scraping/
│
├── main.py                    # Point d'entree - Le fichier qu'on execute
│
├── seo_tools/                 # Package Python (dossier avec __init__.py)
│   ├── __init__.py           # Declare le dossier comme package
│   ├── config.py             # Configuration centralisee
│   ├── utils.py              # Fonctions utilitaires reutilisables
│   ├── email_finder.py       # Module : extraction d'emails
│   ├── social_checker.py     # Module : detection reseaux sociaux
│   ├── seo_score.py          # Module : calcul score SEO
│   ├── teck_stack.py         # Module : detection technologies (API)
│   └── ...                   # Autres modules
│
├── requirements.txt          # Liste des dependances
├── .env                      # Configuration (ne pas committer!)
└── logs/                     # Fichiers de logs
```

### Pourquoi cette organisation ?

Un projet bien organise est plus facile a maintenir et a faire evoluer. Chaque fichier a une responsabilite claire.

**Les packages**

Un package est un dossier contenant un fichier `__init__.py`. Cela permet d'importer le code ainsi :

```python
# Au lieu de copier/coller le code partout
from seo_tools.email_finder import find_emails
from seo_tools.seo_score import audit_seo
```

---

## Les concepts Python

### 1. Les imports et modules

**Fichier : main.py**

```python
import sys                           # Module standard Python
import argparse                      # Pour parser les arguments CLI
import logging                       # Pour les logs
from pathlib import Path             # Pour gerer les chemins de fichiers

# Import depuis notre package seo_tools
from seo_tools.config import config
from seo_tools.email_finder import find_emails
from seo_tools.seo_score import audit_seo
```

**Explication** :

- `import module` : Importe tout le module
- `from module import fonction` : Importe seulement ce dont on a besoin
- `from .config import config` : Le point signifie "depuis le meme package"

### 2. Les fonctions avec documentation

**Fichier : seo_tools/email_finder.py**

```python
def find_emails(url, timeout=None):
    """
    Extrait tous les emails valides presents sur une page web.

    Args:
        url (str): URL du site a analyser
        timeout (int, optional): Temps max d'attente en secondes

    Returns:
        str: Emails trouves separes par virgules, ou "Aucun"

    Examples:
        >>> find_emails("https://example.com")
        'contact@example.com,info@example.com'
    """
    # Code de la fonction...
```

**Explication** :

- Les `"""docstrings"""` documentent la fonction
- `timeout=None` : Parametre optionnel avec valeur par defaut
- La documentation suit le format Google (Args, Returns, Examples)

### 3. La gestion des erreurs (try/except)

**Fichier : seo_tools/teck_stack.py**

```python
try:
    # Code qui peut echouer
    response = requests.post(api_url, json=payload, timeout=timeout)

    if response.status_code == 200:
        data = response.json()
        # Traitement des donnees...

except requests.exceptions.Timeout:
    # Erreur specifique : le serveur met trop de temps
    return "Timeout: L'API ne repond pas"

except requests.exceptions.ConnectionError:
    # Erreur specifique : impossible de se connecter
    return "Erreur de connexion: API inaccessible"

except Exception as e:
    # Erreur generique : attrape tout le reste
    return f"Erreur inattendue: {str(e)}"
```

En production, votre code va rencontrer des erreurs (reseau, serveur en panne, etc.). Sans gestion d'erreur, le programme plante. Avec `try/except`, on gere proprement les problemes.

### 4. Les dictionnaires pour structurer les donnees

**Fichier : main.py**

```python
# Un dictionnaire stocke des paires cle-valeur
results = {
    'url': url,
    'emails': emails,
    'seo_score': seo_score,
    'tech': tech
}

# Acces aux valeurs
print(results['url'])           # https://example.com
print(results.get('emails'))    # contact@example.com

# .get() est plus sur - retourne None si la cle n'existe pas
print(results.get('inexistant'))     # None
print(results.get('inexistant', 0))  # 0 (valeur par defaut)
```

### 5. Les listes et comprehensions

```python
# Liste classique
emails = ['a@test.com', 'b@test.com', 'c@test.com']

# Boucle for classique
emails_majuscules = []
for email in emails:
    emails_majuscules.append(email.upper())

# Meme chose en "list comprehension" (plus pythonique)
emails_majuscules = [email.upper() for email in emails]

# Avec condition (filtrage)
emails_gmail = [e for e in emails if 'gmail' in e]
```

---

## Utiliser une API externe

### Qu'est-ce qu'une API ?

Pouvoir detecter les technologies d'un site (WordPress, React, etc.) est complexe. Plutot que de tout coder nous-memes, on utilise un service externe via son API.

Une API (Application Programming Interface) est un "guichet" qui permet a deux programmes de communiquer. On envoie une requete, on recoit une reponse.

### Comment ca marche dans notre projet

**Fichier : seo_tools/teck_stack.py**

```python
import requests

def detect_tech(url):
    # 1. Preparer les donnees a envoyer
    payload = {"url": url}

    # 2. Definir les headers HTTP
    headers = {
        'Content-Type': 'application/json',  # On envoie du JSON
        'Accept': 'application/json'          # On veut du JSON en retour
    }

    # 3. Faire la requete POST
    response = requests.post(
        "https://api.example.com/analyze",
        json=payload,    # Convertit automatiquement en JSON
        headers=headers,
        timeout=15       # Max 15 secondes d'attente
    )

    # 4. Analyser la reponse
    if response.status_code == 200:
        data = response.json()  # Convertit le JSON en dictionnaire Python
        # ...
```

### Anatomie d'une reponse API

Quand on appelle l'API de detection de technologies, voici ce qu'on recoit :

```json
{
  "url": "https://example.com",
  "technologies": [
    { "name": "WordPress", "version": "6.4", "category": "CMS" },
    { "name": "PHP", "version": "8.1", "category": "Language" },
    { "name": "MySQL", "version": null, "category": "Database" },
    { "name": "Nginx", "version": "1.24", "category": "Server" }
  ],
  "status": "success"
}
```

### Comment on exploite cette reponse

```python
# Convertir la reponse JSON en dictionnaire Python
data = response.json()

# Acceder aux technologies (c'est une liste)
technologies = data.get("technologies", [])
# data.get("cle", []) retourne [] si la cle n'existe pas

# Parcourir la liste pour extraire les noms
noms_tech = []
for tech in technologies:
    # tech est un dictionnaire : {"name": "WordPress", ...}
    nom = tech.get("name", "")
    if nom:
        noms_tech.append(nom)

# Resultat : ["WordPress", "PHP", "MySQL", "Nginx"]

# Joindre en une chaine
resultat = ", ".join(noms_tech)
# Resultat : "WordPress, PHP, MySQL, Nginx"
```

### Les codes HTTP a connaitre

| Code | Signification        | Action                        |
| ---- | -------------------- | ----------------------------- |
| 200  | OK - Succes          | Traiter la reponse            |
| 400  | Bad Request          | Verifier les donnees envoyees |
| 401  | Non autorise         | Verifier l'authentification   |
| 404  | Non trouve           | L'URL n'existe pas            |
| 429  | Trop de requetes     | Attendre avant de reessayer   |
| 500  | Erreur serveur       | Le serveur a un probleme      |
| 503  | Service indisponible | Reessayer plus tard           |

---

## Le Web Scraping

### Qu'est-ce que le scraping ?

Le web scraping est la technique d'extraction de donnees depuis des pages web. Plutot que de lire manuellement le contenu, on utilise du code pour automatiser la tache.

### Etape 1 : Telecharger la page

**Fichier : seo_tools/seo_score.py**

```python
import requests
from bs4 import BeautifulSoup

# Telecharger le HTML de la page
response = requests.get(
    url,
    headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)...'
    },
    timeout=10
)

# Verifier que la requete a reussi
response.raise_for_status()  # Leve une erreur si status != 200

# Le HTML est dans response.text
html_content = response.text
```

**Pourquoi le User-Agent ?**

Certains sites bloquent les requetes qui ne ressemblent pas a un vrai navigateur. Le User-Agent dit "je suis Chrome sur Windows".

### Etape 2 : Parser le HTML avec BeautifulSoup

```python
from bs4 import BeautifulSoup

# Creer un objet soup pour naviguer dans le HTML
soup = BeautifulSoup(html_content, 'html.parser')

# Trouver une balise par son nom
titre = soup.find('title')
print(titre.text)  # "Example Domain"

# Trouver toutes les balises d'un type
tous_les_liens = soup.find_all('a')
for lien in tous_les_liens:
    print(lien.get('href'))  # L'attribut href du lien

# Trouver par attribut
meta_description = soup.find('meta', attrs={'name': 'description'})
if meta_description:
    print(meta_description.get('content'))
```

### Etape 3 : Exemple concret - Extraction du titre SEO

**Fichier : seo_tools/seo_score.py**

```python
# === Critere 1 : Balise Title ===
title_tag = soup.find('title')

# Verifier que la balise existe ET qu'elle a du contenu
if title_tag and title_tag.text:
    # Nettoyer le texte (enlever espaces, retours a la ligne)
    title_text = title_tag.text.strip()
    title_length = len(title_text)

    # Evaluer selon les bonnes pratiques SEO
    if 30 <= title_length <= 60:
        score += 1
        details.append(f"[OK] Title ({title_length} car)")
    elif title_length < 30:
        score += 0.5
        details.append(f"[WARN] Title trop court ({title_length} car)")
    else:
        score += 0.5
        details.append(f"[WARN] Title trop long ({title_length} car)")
else:
    details.append("[KO] Aucune balise <title>")
```

Google affiche environ 60 caracteres du titre dans ses resultats. Un titre trop court manque de mots-cles, un titre trop long sera coupe.

---

## Les expressions regulieres (Regex)

### Qu'est-ce qu'une regex ?

Comment trouver tous les emails dans une page web ? On ne peut pas chercher "contact@example.com" car chaque site a des emails differents. On a besoin d'un "pattern" qui decrit la forme d'un email.

### Anatomie d'un email

```
contact@example.com
│       │       │
│       │       └── Extension (2+ lettres)
│       └── Domaine (lettres, chiffres, tirets)
└── Partie locale (lettres, chiffres, points, etc.)
```

### Le pattern regex pour les emails

**Fichier : seo_tools/email_finder.py**

```python
import re

pattern = r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b'
```

**Decomposition du pattern** :

| Element            | Signification                                       |
| ------------------ | --------------------------------------------------- |
| `\b`               | Limite de mot (debut/fin)                           |
| `[a-zA-Z0-9._%+-]` | Un caractere parmi : lettres, chiffres, . \_ % + -  |
| `+`                | Un ou plusieurs du caractere precedent              |
| `@`                | Le caractere @ litteralement                        |
| `\.`               | Un point (echappe car . a un sens special en regex) |
| `[a-zA-Z]{2,}`     | Au moins 2 lettres (pour .com, .fr, etc.)           |

### Utilisation en Python

```python
import re

texte = """
Contactez-nous : contact@example.com
Support : support@example.fr
Ventes : sales@company.co.uk
Pas un email : image@2x.png
"""

# Trouver tous les emails
pattern = r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b'
emails = re.findall(pattern, texte)

print(emails)
# ['contact@example.com', 'support@example.fr', 'sales@company.co.uk']
# Note : image@2x.png n'est pas trouve car .png n'a que 3 lettres mais
# le pattern le trouverait - d'ou le filtrage supplementaire dans le code
```

### Filtrer les faux positifs

**Fichier : seo_tools/email_finder.py**

```python
# Extensions de fichiers qu'on confond parfois avec des emails
false_positive_extensions = [
    '.png@', '.jpg@', '.jpeg@', '.gif@', '.svg@',
    '.css@', '.js@'
]

# Filtrage
filtered_emails = set()  # Un set elimine automatiquement les doublons
for email in emails:
    email_lower = email.lower()

    # Ignorer si c'est un faux positif
    if any(ext in email_lower for ext in false_positive_extensions):
        continue  # Passer au suivant

    # Ignorer si trop court ou malformed
    if len(email) < 6 or email.count('@') != 1:
        continue

    filtered_emails.add(email_lower)
```

### La recherche approfondie (Deep Search)

**Fichier : seo_tools/email_finder.py**

Les emails ne sont pas toujours sur la page d'accueil. Ils peuvent etre sur `/contact`, `/mentions-legales`, ou `/a-propos`. La fonction `find_emails` propose un mode **deep_search** qui explore automatiquement ces pages.

```python
def find_emails(url, timeout=None, deep_search=True):
    """
    Args:
        url (str): URL du site a analyser
        timeout (int, optional): Timeout de la requete
        deep_search (bool): Si True, explore les pages de contact (defaut: True)
    """
```

**Comment ca fonctionne :**

```python
# 1. Mots-cles pour identifier les pages interessantes
contact_keywords = ['contact', 'nous-contacter', 'mentions-legales',
                    'legal', 'propos', 'about', 'cgv', 'cgu']

# 2. On parcourt tous les liens de la page d'accueil
for a_tag in soup.find_all('a', href=True):
    href = a_tag['href']
    full_url = urljoin(url, href)  # Convertit /contact en https://site.com/contact

    # 3. Verification : rester sur le meme domaine
    if urlparse(full_url).netloc != base_domain:
        continue  # Ignorer les liens externes

    # 4. Verification : le lien contient-il un mot-cle pertinent ?
    link_text = a_tag.get_text().lower()
    link_url_lower = full_url.lower()

    is_relevant = any(kw in link_url_lower for kw in contact_keywords) or \
                  any(kw in link_text for kw in contact_keywords)

    # 5. Si pertinent, ajouter a la liste (max 5 pages)
    if is_relevant and full_url not in visited_urls:
        urls_to_visit.append(full_url)
```

**Concepts Python :**

| Concept                 | Code                             | Explication                                       |
| ----------------------- | -------------------------------- | ------------------------------------------------- |
| Parametres par defaut   | `deep_search=True`               | Active par defaut, desactivable si besoin         |
| `urljoin`               | `urljoin(url, href)`             | Construit une URL complete depuis un lien relatif |
| `urlparse`              | `urlparse(url).netloc`           | Extrait le domaine d'une URL                      |
| `any()` avec generateur | `any(kw in url for kw in liste)` | Verifie si au moins un element correspond         |

**Utilisation :**

```python
# Recherche approfondie (defaut) - explore home + pages contact
emails = find_emails("https://example.com")

# Recherche simple - uniquement la page d'accueil (plus rapide)
emails = find_emails("https://example.com", deep_search=False)
```

---

## Utilisation de l'outil

### Mode interactif

```bash
python main.py
```

Saisissez une URL et obtenez l'analyse. Tapez `quit` pour sortir.

### Analyser un site specifique

```bash
# Analyse rapide (4 modules de base)
python main.py --url https://example.com

# Analyse complete avec insights marketing
python main.py --url https://example.com --full-audit

# Mode verbose (affiche les logs)
python main.py --url https://example.com --verbose
```

### Analyser plusieurs sites (mode batch)

Creez un fichier `sites.csv` :

```csv
url
https://example.com
https://autre-site.fr
https://troisieme.org
```

Lancez l'analyse :

```bash
python main.py --file sites.csv --output resultats.csv
```

### Schema du pipeline complet

Quand vous lancez un audit complet (`--full-audit`), voici le flux d'execution :

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              ENTREE                                         │
│                          URL du site web                                    │
│                    python main.py --url site.com --full-audit               │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         VALIDATION URL                                      │
│                    validate_url() → URL normalisee                          │
│                    Ajoute https:// si manquant                              │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┴───────────────┐
                    │      AUDIT DE BASE (4 modules)│
                    └───────────────┬───────────────┘
                                    │
        ┌───────────────────────────┼───────────────────────────┐
        │                           │                           │
        ▼                           ▼                           ▼
┌───────────────┐           ┌───────────────┐           ┌───────────────┐
│   MODULE 1    │           │   MODULE 2    │           │   MODULE 3    │
│ Email Finder  │           │Social Checker │           │   SEO Audit   │
│               │           │               │           │               │
│ • Home page   │           │ • Facebook    │           │ • Title       │
│ • Deep search │           │ • Twitter/X   │           │ • Meta desc   │
│   - /contact  │           │ • LinkedIn    │           │ • H1, H2...   │
│   - /mentions │           │ • Instagram   │           │ • Images alt  │
│   - /about    │           │ • YouTube     │           │ • HTTPS       │
│               │           │               │           │ • Viewport    │
│ ↓             │           │ ↓             │           │ ↓             │
│ Liste emails  │           │ URLs reseaux  │           │ Score /10     │
└───────────────┘           └───────────────┘           └───────────────┘
        │                           │                           │
        └───────────────────────────┼───────────────────────────┘
                                    │
                                    ▼
                            ┌───────────────┐
                            │   MODULE 4    │
                            │  Tech Stack   │
                            │               │
                            │ • API externe │
                            │ • CMS detect  │
                            │ • Frameworks  │
                            │               │
                            │ ↓             │
                            │ Liste techs   │
                            └───────────────┘
                                    │
                    ┌───────────────┴───────────────┐
                    │  SI --full-audit (3 modules)  │
                    └───────────────┬───────────────┘
                                    │
        ┌───────────────────────────┼───────────────────────────┐
        │                           │                           │
        ▼                           ▼                           ▼
┌───────────────┐           ┌───────────────┐           ┌───────────────┐
│   MODULE 5    │           │   MODULE 6    │           │   MODULE 7    │
│  Performance  │           │Content Audit  │           │Metadata Audit │
│               │           │               │           │               │
│ • Load time   │           │ • Word count  │           │ • Schema.org  │
│ • Page size   │           │ • Text/HTML   │           │ • Open Graph  │
│ • Compression │           │ • Keywords    │           │ • Sitemap.xml │
│ • TTFB        │           │ • Headings    │           │ • Robots.txt  │
│               │           │               │           │               │
│ ↓             │           │ ↓             │           │ ↓             │
│ Score /10     │           │ Score /10     │           │ Score /10     │
└───────────────┘           └───────────────┘           └───────────────┘
        │                           │                           │
        └───────────────────────────┼───────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                            MODULE 8                                         │
│                      MARKETING INSIGHTS                                     │
│                                                                             │
│    Agregation de TOUS les resultats precedents pour generer :               │
│                                                                             │
│    • Quick Wins : Actions prioritaires a faible effort                      │
│    • Opportunites de conversion : Leviers business                          │
│    • Resume marketing : Synthese actionnable                                │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              SORTIE                                         │
│                                                                             │
│    Console (defaut)     │     --json          │    --file + --output        │
│    Affichage formate    │     JSON structure  │    Export CSV               │
│    avec couleurs        │     pour n8n/API    │    pour Excel               │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Correspondance modules / fichiers

| Module             | Fichier                           | Entree       | Sortie                    |
| ------------------ | --------------------------------- | ------------ | ------------------------- |
| Email Finder       | `seo_tools/email_finder.py`       | URL          | Liste emails (string)     |
| Social Checker     | `seo_tools/social_checker.py`     | URL          | Dict {reseau: url}        |
| SEO Audit          | `seo_tools/seo_score.py`          | URL          | Score, details, HTTP code |
| Tech Stack         | `seo_tools/teck_stack.py`         | URL          | Liste technologies        |
| Performance        | `seo_tools/performance_audit.py`  | URL          | Score, metriques          |
| Content            | `seo_tools/content_audit.py`      | URL          | Score, mots-cles          |
| Metadata           | `seo_tools/metadata_audit.py`     | URL          | Score, Schema.org, OG     |
| Marketing Insights | `seo_tools/marketing_insights.py` | Dict results | Quick wins, opportunites  |

---

---

## Aller plus loin

### Ressources pour approfondir

- **Python** : [Documentation officielle](https://docs.python.org/fr/3/)
- **Requests** : [Documentation Requests](https://requests.readthedocs.io/)
- **BeautifulSoup** : [Documentation BS4](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- **Regex** : [Regex101](https://regex101.com/) - Testez vos regex en ligne
- **APIs** : [HTTP Status Codes](https://httpstatuses.com/)

### Bonnes pratiques a retenir

1. **Toujours gerer les erreurs** avec `try/except`
2. **Documenter vos fonctions** avec des docstrings
3. **Utiliser un environnement virtuel** pour chaque projet
4. **Ne jamais committer de données sensibles** (mots de passe, cles API)

---

## Resume des concepts

| Concept       | Fichier exemple | Ce que ca fait                         |
| ------------- | --------------- | -------------------------------------- |
| Imports       | main.py         | Reutiliser du code d'autres fichiers   |
| Packages      | seo_tools/      | Organiser le code en modules           |
| try/except    | teck_stack.py   | Gerer les erreurs proprement           |
| Requetes HTTP | email_finder.py | Telecharger des pages web              |
| Parsing HTML  | seo_score.py    | Extraire des donnees du HTML           |
| Regex         | email_finder.py | Trouver des patterns dans du texte     |
| APIs          | teck_stack.py   | Communiquer avec des services externes |
| Dictionnaires | main.py         | Stocker des donnees structurees        |
| Fichiers .env | config.py       | Separer configuration et code          |

---

## Avertissement

Ce projet a ete developpe dans un **contexte pedagogique** pour l'apprentissage de Python.

**Il n'est pas destine a une utilisation professionnelle ou en production.**

Limitations :

- Les performances ne sont pas optimisees pour un usage intensif
- La gestion des erreurs est simplifiee a des fins didactiques
- Le scraping de sites web peut violer leurs conditions d'utilisation
