# Explication du projet — Système HSE (Suivi des Risques Industriels et Accidents de Travail)

## Contexte général

**Cours :** Analyse Informatique / Programmation Orientée Objet  
**Enseignant :** M. KALOMBO Oscar  
**Établissement :** Université Loyola du Congo — Faculté d'Ingénierie ULC-Icam  
**Niveau :** L2 Maintenance et Génie Industriel  
**Année académique :** 2025–2026  
**Étudiante :** FANSAK à FANSAK Lucrece  

Les entreprises industrielles doivent surveiller les incidents, analyser les risques, planifier des inspections et suivre les actions correctives. L'objectif global est d'améliorer la sécurité, réduire les accidents et garantir une traçabilité complète des événements HSE (Hygiène, Sécurité, Environnement).

---

## Problématique à résoudre

Actuellement, la gestion HSE dans un contexte industriel souffre souvent de :

- Des déclarations d'incidents dispersées (papier, fichiers Excel, emails).
- Un suivi difficile des actions correctives et des risques identifiés.
- Une planification d'inspections et de formations peu centralisée.
- Une traçabilité insuffisante pour produire des rapports fiables.

**Point de friction majeur :** l'absence d'un outil unifié permettant à tous les acteurs (opérateurs, responsables HSE, superviseurs, inspecteurs, auditeurs) de collaborer sur un même système avec des rôles distincts.

---

## Solution attendue

Développer une **application de bureau/mobile légère** nommée **Système de Suivi des Risques Industriels et des Accidents de Travail (HSE Management System)**, en :

| Composant | Technologie imposée | Version utilisée |
|-----------|---------------------|------------------|
| Langage | Python | 3.14 |
| Interface graphique | Flet | 0.85.3 |
| Base de données locale | SQLite | (intégré Python) |
| Architecture | Couches découplées (Clean / Hexagonale) | — |

> **Note importante :** Le document d'analyse fournit un schéma MySQL (`hse_db`). Pour le projet POO, ce schéma doit être **adapté en SQLite** tout en conservant la même logique métier et les mêmes entités.

---

## Parties prenantes (utilisateurs cibles)

| Acteur | Rôle dans le système |
|--------|----------------------|
| Opérateur / Employé | Déclare les incidents et near-miss |
| Responsable HSE | Reçoit les alertes, affecte les actions correctives, planifie les inspections |
| Superviseur | Valide la clôture des actions, met à jour les statuts |
| Inspecteur | Saisit les rapports d'inspection |
| Auditeur | Consulte et exporte les rapports périodiques |
| Administrateur | Gère les utilisateurs et les droits d'accès |

---

## Objectifs fonctionnels du système

Le MVP doit permettre de :

1. **Centraliser** la déclaration des incidents et near-miss (date, lieu, description, gravité, pièces jointes).
2. **Gérer** les risques industriels (identification, évaluation, priorisation).
3. **Suivre** les actions correctives (création, assignation, échéance, clôture).
4. **Planifier** et enregistrer les inspections avec rapports associés.
5. **Gérer** les formations et le suivi d'aptitude des employés.
6. **Gérer** les équipements et leurs maintenances.
7. **Produire** des rapports HSE et des exports pour les auditeurs.
8. **Contrôler l'accès** par rôle utilisateur (authentification et gestion des profils).
9. **CRUD complet** sur chaque entité (Créer, Lire, Modifier, Supprimer).

---

## Objectifs techniques (contraintes POO)

Le guide d'évaluation impose strictement :

### 1. Paradigme POO
- Tout concept clé (Entité, Service, Vue, Repository) encapsulé dans une **classe**.
- **Typage obligatoire** (`typing`) sur attributs, variables et signatures de méthodes.
- Usage d'**abstractions** via `typing.Protocol` pour les interfaces.

### 2. Architecture en couches (couplage faible)

```
Views (Flet)  →  Services (logique métier)  →  Protocols  →  Repositories (SQLite)
                      ↕
                   Models (DTO)
```

- Les **vues Flet ne contactent jamais SQLite directement**.
- Les **services** contiennent la logique métier et appellent les repositories via des protocoles.
- Les **repositories** implémentent la persistance SQLite (DAO).
- Les **DTO** (Models) transportent les données sans logique métier.

### 3. Arborescence de code obligatoire

```
MonProjetPOO/
├── Models/          # DTO typés
├── Services/        # Logique métier + protocols.py + utils.py
├── Repositories/    # Implémentations SQLite
├── Views/           # Écrans et composants Flet
├── database.db      # Créé au premier lancement
└── main.py          # Point d'entrée + injection de dépendances
```

### 4. Compatibilité Flet 0.85.3

L'application utilise Flet 0.85.3 qui introduit plusieurs changements d'API par rapport aux versions antérieures :

| API dépréciée / supprimée | Remplacement |
|---------------------------|-------------|
| `ft.app(target=main)` | `ft.run(app_main)` |
| `ft.padding.symmetric(h, v)` | `ft.Padding(left=h, top=v, right=h, bottom=v)` |
| `ft.Tab(text=...)` | `ft.Tab(label=...)` |
| `ft.Tabs(tabs=[...])` | `ft.Tabs(content=ft.Column([ft.TabBar(...), ft.TabBarView(...)]), length=N)` |
| `ft.Center(content=...)` | `ft.Container(content=..., alignment=ft.alignment.Alignment(0, 0))` |
| `ft.FilePicker(on_result=cb)` + `page.overlay.append()` | Service async : `await file_picker.pick_files()` via `page.run_task()` |

---

## Modèle de données (entités principales)

D'après le MCD / MLD fourni, les tables à implémenter en SQLite :

| Entité | Rôle |
|--------|------|
| `employe` | Personnel de l'entreprise |
| `utilisateur` | Comptes applicatifs liés aux employés, avec rôles |
| `site` | Sites industriels |
| `equipement` | Équipements localisés sur un site |
| `maintenance` | Historique de maintenance des équipements |
| `incident` | Déclarations d'accidents / near-miss |
| `victime` | Personnes impliquées dans un incident |
| `piece_jointe` | Fichiers attachés aux incidents ou actions |
| `risque` | Risques identifiés et évalués |
| `inspection` | Inspections planifiées / réalisées |
| `inspection_risque` | Table associative inspection ↔ risque |
| `action_corrective` | Actions liées à un incident ou un risque |
| `formation` | Sessions de formation HSE |
| `employe_formation` | Table associative employé ↔ formation |

---

## Processus métier principaux (MCT)

1. **Gérer un incident** : recevoir → valider/classer → analyser → créer action(s) → suivre → clôturer.
2. **Gérer les risques** : identifier → évaluer → prioriser.
3. **Inspections et audits** : planifier → réaliser → rapporter.
4. **Formations** : planifier → inscrire → contrôler validité.
5. **Rapports HSE** : extraire indicateurs → produire rapports.

---

## Livrables attendus (évaluation finale)

### Partie 1 — Fiche Projet (document écrit)
Sections à compléter (5 lignes max par section sauf difficultés) :
- Identification de l'équipe (membres et rôles)
- Problématique
- Solution proposée
- Utilisateurs cibles
- Objectifs et résultats attendus du MVP
- Avantages
- Innovation
- Difficultés rencontrées et solutions
- 3 à 5 mots-clés

### Partie 2 — Présentation PowerPoint (scénarisation)
- Diapositive 1 : Problématique
- Diapositive 2 : Solution (nom, logo/capture, technologies)
- Diapositive 3 : User Persona (profil complet)
- Diapositives 4 à 7 : Storyboard du scénario d'usage (4 à 6 cases)

### Partie 3 — Documentation technique
Diagrammes UML à produire :
- Diagramme de contexte
- Diagramme des cas d'utilisation
- MCD (Entité/Association)
- Diagramme de classes Python
- Diagramme d'activité / userflow global
- Diagrammes de séquences (par cas d'utilisation principal)
- Diagramme des paquetages (architecture en couches)

+ Liste détaillée des classes, rôles et méthodes typées par dossier.

### Partie 4 — Vidéo de présentation (< 6 minutes)
| Durée | Contenu |
|-------|---------|
| 0:00–0:45 | Introduction, équipe, problématique, solution |
| 0:45–1:45 | Persona et scénario d'usage |
| 1:45–3:00 | Architecture technique (MCD, classes, séquences, POO) |
| 3:00–5:30 | Démonstration live du MVP (CRUD + vérification SQLite) |
| 5:30–6:00 | Conclusion et difficultés surmontées |

### Partie 5 — Application fonctionnelle (MVP)
- Application Flet exécutable
- Persistance SQLite fiable
- Cycle métier complet démontrable (ex. : déclarer un incident → créer une action → clôturer)
- Respect strict de l'architecture en couches

---

## Résultats attendus concrets (indicateurs de succès MVP)

À l'issue du projet, l'utilisateur doit pouvoir :

- [x] Se connecter avec un compte et un rôle défini.
- [x] Déclarer un incident complet (date, lieu, gravité, description).
- [x] Associer des victimes et des pièces jointes à un incident.
- [x] Créer et suivre une action corrective avec échéance et statut.
- [x] Enregistrer et évaluer un risque (probabilité, gravité, niveau).
- [x] Planifier une inspection et enregistrer un rapport.
- [x] Gérer au minimum un employé, un équipement et une maintenance.
- [x] Consulter ou exporter un rapport HSE basique.
- [x] Vérifier que les données persistent dans `database.db` après redémarrage.
- [x] Modifier et supprimer des enregistrements (CRUD complet sur tous les modules).

**Indicateur de performance visé (exemple du guide) :** réaliser un cycle complet de gestion d'incident en moins de quelques minutes, avec persistance locale 100 % fiable.

---

## Critères d'évaluation et points de vigilance

| Critère | Attente |
|---------|---------|
| POO Python | Classes bien définies, typage complet, pas de fonctions globales éparpillées |
| Couplage faible | Views → Services → Protocols → Repositories (jamais View → SQLite) |
| Architecture | Respect de l'arborescence imposée avec `__init__.py` |
| Documentation | UML complets + fiche projet + PPT + vidéo |
| **Pénalité LLM** | **−5 points sur 20** si le code principal est généré par IA — l'architecture et les algorithmes doivent être conçus personnellement ; l'IA ne sert qu'assistant (bugs, doc Flet) |

---

## Communication entre acteurs (MCC — rappel fonctionnel)

| N° | Flux | Message |
|----|------|---------|
| 1 | Opérateur → Système | Déclaration d'incident |
| 2 | Système → Responsable HSE | Notification / alerte selon gravité |
| 3 | Responsable HSE → Système | Affectation action corrective / planification inspection |
| 4 | Superviseur → Système | Validation de clôture d'action |
| 5 | Inspecteur → Système | Saisie rapport d'inspection |
| 6 | Système → Auditeur | Export / génération de rapports |

Ces flux guident les **cas d'utilisation** et les **écrans Flet** à concevoir.
