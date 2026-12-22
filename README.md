# EventTech – Plateforme de gestion d’événements et de billetterie

Projet final de Gestion des Technologies de l’Information (ISG Sousse, 3ème LIG, groupe 3LIG-G2).
Plateforme web basée sur **Odoo 19 Community**, couplée à des workflows d’automatisation **n8n**, le tout dans des conteneurs **Docker**.

## Équipe

| Membre | Rôle |
|---|---|
| Aichatou Camara (cheffe d’équipe) | Coordination, validation des Pull Requests, liaison Odoo → n8n, diagramme de cas d’utilisation, README, présentation |
| Assanatou Diallo | Module Odoo `eventtech` : sponsors et intervenants |
| Aminata Traore | Workflow n8n (badge avec QR Code) et diagramme BPMN |
| Kassoum Cisse | Configuration d’Odoo natif ; dans le module `eventtech` : stands et contrôle d’accès par QR Code |

## Fonctionnalités

- Création et publication d’événements, vente de billets en ligne et inscription des participants (modules natifs Odoo).
- Gestion des sponsors et des intervenants (module `eventtech`).
- Génération automatique d’un badge personnalisé avec QR Code à chaque inscription, envoyé par email (workflow n8n).
- Gestion des stands (statuts, code unique par événement) et contrôle d’accès par QR Code : scanner, journal des accès et visites de stands (module `eventtech`).

## Architecture

Trois conteneurs Docker, définis dans `docker-compose.yml` :

| Service | Image | Adresse |
|---|---|---|
| Odoo | `odoo:19.0` | http://localhost:8069 |
| PostgreSQL | `postgres:16` | interne (port 5432) |
| n8n | `n8nio/n8n` | http://localhost:5678 |

Pour que l’appel automatique fonctionne, Odoo envoie un webhook à n8n à chaque nouvelle inscription. À l’intérieur de Docker, les services se joignent par leur nom : `http://odoo:8069` et `http://n8n:5678`.

## Structure du dépôt

```
projet-erp-eventtech/
├── docker-compose.yml     # Odoo + PostgreSQL + n8n
├── config/odoo.conf       # configuration d’Odoo
├── custom_addons/
│   └── eventtech/         # module Odoo personnalisé
├── workflows/             # exports .json des workflows n8n
├── docs/                  # diagrammes (cas d’utilisation, BPMN)
└── README.md
```

## Prérequis

- Docker Desktop (démarré avant toute commande `docker`)
- Git
- Visual Studio Code, avec les extensions Docker et Python

## Installation et lancement

1. Cloner le dépôt :
   ```bash
   git clone https://github.com/AboubacarCamara868/projet-erp-eventtech.git
   cd projet-erp-eventtech
   ```
2. Lancer les conteneurs :
   ```bash
   docker compose up -d
   docker ps
   ```
   Les trois conteneurs (`db`, `odoo`, `n8n`) doivent afficher `Up`. Le premier lancement télécharge les images et peut durer plusieurs minutes.
3. Ouvrir Odoo sur http://localhost:8069 et n8n sur http://localhost:5678.

Pour tout arrêter : `docker compose down` (les données sont conservées dans les volumes Docker).

## Configuration d’Odoo

1. Sur http://localhost:8069, créer la base de données :
   - Master Password : `master_password_123`
   - Nom de la base : `db_projet`
   - Email : `admin@projet.com`
   - Mot de passe : `admin`
   - Pays : Tunisie, sans données de démonstration
2. Dans **Apps**, installer : Événements, Site Web, eCommerce, Email Marketing, Ventes et Facturation.
3. Activer le module personnalisé : mode développeur (`http://localhost:8069/odoo?debug=1`), puis **Apps → Mettre à jour la liste des applications**, rechercher `EventTech` (en retirant le filtre « Apps ») et cliquer sur **Activer**. Après une modification du module, utiliser **⋮ → Mettre à niveau**.

> Les identifiants ci-dessus sont des identifiants de test pour le projet.

## Configuration de n8n

1. Sur http://localhost:5678, créer le compte administrateur local.
2. Créer la credential **Odoo API** :
   - Site URL : `http://odoo:8069`
   - Base de données : `db_projet`
   - Utilisateur : `admin@projet.com`
   - Mot de passe : `admin`
3. Importer le workflow : créer un nouveau workflow, puis menu **⋯ → Import from file** et choisir `workflows/badge-qrcode.json`.
4. Dans le nœud **Send an Email**, créer sa propre credential SMTP (par exemple Gmail avec un mot de passe d’application). Les identifiants d’envoi ne sont jamais versionnés.
5. Dans les nœuds Odoo, choisir la credential créée à l’étape 2, puis cliquer sur **Publish**.

## Règle d’automatisation Odoo → n8n

Cette règle est enregistrée dans la base de données d’Odoo, pas dans Git : il faut la créer une fois par instance.

1. Mode développeur, puis **Paramètres → Technique → Règles d’automatisation → Nouveau** (installer le module Automation Rules s’il manque).
2. Nom : `Inscription → n8n`. Modèle : **Inscription à l’événement** (`event.registration`). Déclencher : à la création (pas « Après la création », qui est différé).
3. **Ajouter une action → Envoyer une notification webhook**, avec l’URL :
   ```
   http://n8n:5678/webhook/inscription-evenement
   ```
4. Enregistrer. Chaque nouvelle inscription déclenche alors le workflow, visible dans l’onglet **Executions** de n8n.

## Module Odoo `eventtech`

Situé dans `custom_addons/eventtech/` :

- `eventtech.sponsor` : nom, logo, site web, email, niveau (or, argent, bronze), montant, événement.
- `eventtech.speaker` : nom, photo, email, société, biographie, titre de l’intervention, événement.
- Extension de `event.registration` : `badge_sent` (badge envoyé) et `qr_token` (jeton du QR Code), mis à jour par n8n.
- Stands : modèle, vues, statuts (Disponible, Réservé, Confirmé, Annulé) et code unique par événement.
- Contrôle d’accès : scanner de QR Code (il reconnaît le jeton EventTech, le code-barres natif d’Odoo et le `qr_token` du workflow n8n), journal des accès et visites de stands.

## Workflow n8n : badge avec QR Code

Fichier : `workflows/badge-qrcode.json`.

1. **Webhook** : reçoit l’inscription envoyée par Odoo (`POST /webhook/inscription-evenement`).
2. **Get a record** : relit l’inscription complète dans Odoo à partir de son identifiant.
3. **HTTP Request** : génère le QR Code (contenu `EVT-<id>`).
4. **HTML** : compose le badge personnalisé.
5. **Send an Email** : envoie le badge au participant.
6. **Mise à jour d’Odoo** : met `badge_sent` à `true` sur l’inscription.

## Diagrammes

Les diagrammes de modélisation sont dans le dossier `docs/` :

![Diagramme de cas d’utilisation](docs/Diagramme_cas_utilisation_EventTech.png)

Le diagramme BPMN du processus d’inscription et de génération du badge s’y trouve aussi.

## Travail en équipe (Git)

```bash
git checkout main
git pull origin main
git checkout -b feature/nom-de-la-tache
# ... développer ...
git add .
git commit -m "feat: description claire"
git push origin feature/nom-de-la-tache
```

Puis ouvrir une Pull Request sur GitHub, validée par la cheffe d’équipe avant la fusion dans `main`.

## Dépannage

- **`docker` ne répond pas** : Docker Desktop n’est pas démarré.
- **Erreur « authentication required » au téléchargement des images** : exécuter `docker logout`, puis relancer `docker compose up -d`.
- **Odoo ne démarre pas (port 8069 occupé)** : un Odoo installé sous Windows tourne déjà. Arrêter ses services dans `services.msc`.
- **Les inscriptions n’apparaissent pas dans n8n** : vérifier que le workflow est publié, que l’URL de la règle utilise `n8n` (et non `localhost`) et que le déclencheur n’est pas « Après la création ».
