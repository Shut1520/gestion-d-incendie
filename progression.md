# Progression du projet HSE — Liste des tâches

> **Légende :** `[ ]` à faire · `[~]` en cours · `[x]` terminé

---

## Phase 0 — Préparation et cadrage

- [x] Lire et analyser le document d'analyse (`Travail_informatique (3).pdf`)
- [x] Lire et analyser le guide POO Python (`Guide du Projet POO Python.pdf`)
- [x] Rédiger `explication_projet.md`
- [x] Rédiger `progression.md`
- [x] Rédiger `mémoire.md`
- [ ] Valider le périmètre MVP avec l'enseignant (si nécessaire)
- [x] Définir les membres de l'équipe et leurs rôles (Fiche Projet §1) — équipe de 3 (1 nom confirmé + 2 placeholders)

---

## Phase 1 — Rédaction documentaire (Fiche Projet)

- [ ] Rédiger la **problématique** (5 lignes max)
- [ ] Rédiger la **solution** proposée (5 lignes max)
- [ ] Définir les **utilisateurs cibles** (5 lignes max)
- [ ] Formuler les **objectifs et résultats attendus** du MVP (5 lignes max)
- [ ] Décrire les **avantages** (5 lignes max)
- [ ] Justifier l'**innovation** (5 lignes max)
- [ ] Documenter les **difficultés et solutions** (au fur et à mesure)
- [ ] Choisir **3 à 5 mots-clés**

---

## Phase 2 — Modélisation UML et conception

### 2.1 Diagrammes conceptuels
- [ ] Diagramme de **contexte** (système ↔ acteurs externes)
- [ ] Diagramme des **cas d'utilisation** (tous les acteurs)
- [ ] Reprendre / adapter le **MCD** du document d'analyse (Entité/Association)
- [ ] Diagramme de **classes Python** (DTO, Services, Repositories, Views)
- [ ] Diagramme d'**activité / userflow** global
- [ ] Diagrammes de **séquences** (un par cas d'utilisation principal) :
  - [ ] Déclarer un incident
  - [ ] Affecter une action corrective
  - [ ] Valider clôture d'action
  - [ ] Saisir un rapport d'inspection
  - [ ] Générer un rapport HSE
- [ ] Diagramme des **paquetages** (Models / Services / Repositories / Views)

### 2.2 Spécification des classes
- [x] Lister tous les **DTO** (Models/) avec attributs typés
- [x] Lister tous les **Protocols** (Services/protocols.py)
- [x] Lister tous les **Services** avec méthodes et règles métier
- [x] Lister tous les **Repositories SQLite** avec requêtes associées
- [x] Lister toutes les **Views Flet** avec méthodes `build()` et gestionnaires d'événements

---

## Phase 3 — Base de données SQLite

- [x] Adapter le script SQL MySQL du document d'analyse vers **SQLite**
- [x] Créer le module d'initialisation de la base (`database.db`)
- [x] Implémenter les scripts de création des **14 tables** :
  - [x] `employe`
  - [x] `utilisateur`
  - [x] `site`
  - [x] `equipement`
  - [x] `maintenance`
  - [x] `incident`
  - [x] `victime`
  - [x] `risque`
  - [x] `inspection`
  - [x] `inspection_risque`
  - [x] `action_corrective`
  - [x] `piece_jointe`
  - [x] `formation`
  - [x] `employe_formation`
- [x] Préparer un **jeu de données de test** (INSERT d'exemple)
- [x] Tester l'intégrité référentielle (clés étrangères, CASCADE)

---

## Phase 4 — Implémentation backend (Models + Repositories + Services)

### 4.1 Structure du projet
- [x] Créer l'arborescence `HSE_systeme/`
- [x] Ajouter les fichiers `__init__.py` dans chaque dossier

### 4.2 Models (DTO)
- [x] `EmployeDTO`
- [x] `UtilisateurDTO`
- [x] `SiteDTO`
- [x] `EquipementDTO`
- [x] `MaintenanceDTO`
- [x] `IncidentDTO`
- [x] `VictimeDTO`
- [x] `RisqueDTO`
- [x] `InspectionDTO`
- [x] `ActionCorrectiveDTO`
- [x] `PieceJointeDTO`
- [x] `FormationDTO`
- [x] `EmployeFormationDTO`

### 4.3 Protocols (interfaces)
- [x] `IEmployeRepository`
- [x] `IUtilisateurRepository` → `IAuthRepository`
- [x] `IIncidentRepository`
- [x] `IRisqueRepository`
- [x] `IActionCorrectiveRepository`
- [x] `IInspectionRepository`
- [x] `IEquipementRepository`
- [x] `IMaintenanceRepository`
- [x] `IFormationRepository`
- [x] `IPieceJointeRepository` / `IRapportRepository`

### 4.4 Repositories SQLite
- [x] Implémenter chaque repository (CRUD + requêtes métier)
- [x] Mapper les lignes SQL → DTO
- [x] Gérer les transactions et les erreurs SQLite

### 4.5 Services (logique métier)
- [x] `AuthService` — connexion, vérification rôle
- [x] `IncidentService` — déclaration, classification gravité, statuts
- [x] `ActionCorrectiveService` — création, assignation, clôture
- [x] `RisqueService` — identification, calcul niveau de risque
- [x] `InspectionService` — planification, rapport
- [x] `EquipementService` — gestion équipements + maintenances
- [x] `FormationService` — inscriptions, validité
- [x] `RapportService` — extraction indicateurs, export
- [x] Règles métier : validation des champs, notifications selon gravité, etc.

---

## Phase 5 — Interface Flet (Views)

### 5.1 Écrans principaux
- [x] Écran de **connexion** (login / mot de passe)
- [x] **Tableau de bord** selon rôle (Opérateur, HSE, Superviseur, etc.)
- [x] Formulaire de **déclaration d'incident**
- [x] Liste et détail des **incidents**
- [x] Gestion des **actions correctives**
- [x] Gestion des **risques**
- [x] Gestion des **inspections**
- [x] Gestion **employés / formations**
- [x] Gestion **équipements / maintenances**
- [x] Écran **rapports / exports**

### 5.2 Composants réutilisables
- [x] `components.py` — boutons, listes, champs stylisés
- [x] Navigation entre écrans (NavigationRail Flet)
- [x] Gestion des messages d'erreur / succès (SnackBar)
- [x] Boutons Modifier/Supprimer dans `data_table()` (`on_edit`, `on_delete`)

### 5.3 Intégration
- [x] `main.py` — injection de dépendances (Repository → Service → View)
- [x] Tester le lancement : `python main.py`

### 5.4 CRUD complet (tous les modules)
- [x] Boutons Modifier (crayon bleu) et Supprimer (poubelle rouge) sur chaque ligne
- [x] Méthodes `_edit_*` et `_delete_*` dans chaque vue de module
- [x] Pré-remplissage du formulaire en mode édition (`_editing_id`)
- [x] Modules couverts : Incidents, Actions, Risques, Inspections, Employés, Sites, Équipements, Maintenances, Formations

---

## Phase 6 — Fonctionnalités transverses

- [x] Authentification et contrôle d'accès par rôle
- [x] Gestion des pièces jointes (service et interface UI intégrée)
- [x] Notifications internes (alerte gravité incident → message SnackBar)
- [x] Génération de code référence incident (ex. `INC-2026-0001`)
- [x] Calcul automatique du niveau de risque (probabilité × gravité)

---

## Phase 7 — Tests et validation MVP

- [x] Tester le cycle complet : **déclarer incident → action corrective → clôture** (backend + UI)
- [x] Tester la persistance après redémarrage de l'application
- [x] Tester chaque rôle utilisateur (droits d'accès via NavigationRail)
- [x] Vérifier les données dans `database.db` (smoke test Python)
- [x] Corriger les bugs identifiés lors des tests manuels Flet
- [x] Tests CRUD complets (Create/Read/Update/Delete) sur tous les modules
- [ ] Mesurer le temps d'un cycle métier complet

### 7.1 Corrections compatibilité Flet 0.85.3
- [x] `ft.app()` → `ft.run(app_main)` (API dépréciée)
- [x] `ft.padding.symmetric()` → `ft.Padding(left=, top=, right=, bottom=)`
- [x] `ft.Tab(text=)` → `ft.Tab(label=)`
- [x] `ft.Tabs(tabs=[...])` → `ft.Tabs(content=ft.Column([ft.TabBar, ft.TabBarView]), length=N)`
- [x] `ft.Center` → `ft.Container(alignment=ft.alignment.Alignment(0, 0))`
- [x] `ft.FilePicker(on_result=...)` → Service async avec `page.run_task()` + `await pick_files()`

### 7.2 Corrections architecture et bugs
- [x] `hash_password` déplacé dans `Services/utils.py` (AuthService ne dépend plus de Repositories)
- [x] `int(None)` guard dans `FormationModuleView._inscrire()`
- [x] `next_incident_reference` : `COUNT(*) + 1` → `MAX(id_incident) + 1`

---

## Phase 8 — Présentation PowerPoint

- [ ] Diapositive 1 — Problématique (titre, chiffres, citation)
- [ ] Diapositive 2 — Solution (nom, capture, technologies)
- [ ] Diapositive 3 — User Persona complet
- [ ] Diapositives 4–7 — Storyboard (4 à 6 cases) :
  - [ ] Case 1 : Déclencheur / besoin initial
  - [ ] Case 2 : Accès à l'application
  - [ ] Case 3 : Action clé (saisie incident)
  - [ ] Case 4 : Résultat obtenu (action clôturée, rapport)

---

## Phase 9 — Vidéo de présentation (< 6 min)

- [ ] Script rédigé selon le découpage imposé
- [ ] Enregistrement :
  - [ ] 0:00–0:45 — Intro + problématique + solution
  - [ ] 0:45–1:45 — Persona + scénario
  - [ ] 1:45–3:00 — Doc technique (architecture, UML)
  - [ ] 3:00–5:30 — Démo live MVP
  - [ ] 5:30–6:00 — Conclusion + difficultés
- [ ] Montage et vérification durée (< 6 minutes)

---

## Phase 10 — Finalisation et remise

- [ ] Relecture complète de la Fiche Projet
- [ ] Vérification de tous les diagrammes UML
- [ ] Vérification du respect de l'architecture (pas de couplage View→SQLite)
- [ ] Vérification du typage Python sur tout le code
- [ ] Package final : code source + `database.db` + docs + PPT + vidéo
- [ ] Remise avant la date limite d'évaluation

---

## Priorisation MVP (si le temps manque)

Fonctionnalités **indispensables** pour une note minimale viable :

1. Auth utilisateur + rôles de base ✅
2. CRUD complet incidents (déclaration + liste + détail + modifier + supprimer) ✅
3. Actions correctives liées aux incidents (CRUD complet) ✅
4. Persistance SQLite + architecture en couches respectée ✅
5. Au moins 1 écran de démo fonctionnel dans la vidéo

Fonctionnalités **secondaires** (après MVP core) :

- Risques, inspections, formations, maintenances ✅ (CRUD complet)
- Pièces jointes, exports avancés ✅
- Notifications automatiques ✅
