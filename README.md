# Stagia.tn

Plateforme de recrutement et de gestion des stages basée sur Odoo 19 Community et n8n.

## Prérequis
- Docker Desktop
- Git / GitHub Desktop

## Lancer le projet
1. Cloner le dépôt
2. Ouvrir un terminal dans le dossier du projet
3. Lancer : `docker compose up -d`
4. Odoo : http://localhost:8069
5. n8n : http://localhost:5678

## Structure
- `custom_addons/` : modules Odoo personnalisés (stagia_management, stagia_evaluation)
- `workflows/` : exports JSON des workflows n8n
- `config/odoo.conf` : configuration d'Odoo

## Équipe
Imen Dimassi – Ons Gaaloul – Sarra Hajjar – Ala Fouda (3 LIG – Groupe 3)