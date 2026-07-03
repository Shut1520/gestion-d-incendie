# Guide d'utilisation — HSE Système

> **Projet :** HSE Système (Suivi des Risques Industriels et Accidents de Travail)  
> **Stack :** Python 3.14 · Flet 0.85.3 · SQLite  
> **Dossier application :** `HSE_systeme/`  
> **Ce guide est enrichi progressivement au fil du développement.**

---

## Équipe projet (3 membres)

| Membre | Rôle | Responsabilités |
|--------|------|-----------------|
| **FANSAK à FANSAK Lucrece** | Chef de projet | Architecture, services métier, coordination, documentation |
| **[Membre 2 — à compléter]** | Backend / BDD | Repositories SQLite, schéma, jeux de données |
| **[Membre 3 — à compléter]** | Interface Flet | Vues, navigation, composants graphiques |

---

## 1. Installation et lancement

### Prérequis

- Python 3.10 ou supérieur
- Connexion internet (uniquement pour l'installation de Flet)

### Installation des dépendances

Ouvrir un terminal dans le dossier `HSE_systeme/` :

```powershell
cd c:\Users\gilwa\Documents\lucrece\HSE_systeme
pip install -r requirements.txt
```

### Lancer l'application

```powershell
python main.py
```

Au **premier lancement** :
- le fichier `database.db` est créé automatiquement ;
- les **14 tables** SQLite sont initialisées ;
- un **jeu de données de démonstration** est inséré ;
- les dossiers `uploads/` et `exports/` sont créés si nécessaire.

---

## 2. Rôles et permissions

| Rôle | Description | Modules accessibles |
|------|-------------|-------------------|
| `operateur` | Déclare les incidents et near-miss | Dashboard, Incidents |
| `responsable_hse` | Reçoit les alertes, affecte les actions, planifie les inspections | Dashboard, Incidents, Actions, Risques, Inspections, Employés, Sites, Équipements, Maintenances, Formations, Rapports |
| `superviseur` | Valide la clôture des actions, met à jour les statuts | Dashboard, Incidents, Actions |
| `inspecteur` | Saisit les rapports d'inspection et évalue les risques | Dashboard, Risques, Inspections |
| `auditeur` | Consulte et exporte les rapports périodiques | Dashboard, Rapports |
| `admin` | Gère les utilisateurs et les droits d'accès | **Tous les modules** (y compris Utilisateurs) |

---

## 3. Comptes utilisateurs

### 3.1 Création d'un compte (Administrateur uniquement)

1. Se connecter avec un compte **admin**.
2. Aller dans le module **Utilisateurs** (menu latéral).
3. Remplir :
   - **Nom d'utilisateur** : identifiant de connexion unique
   - **Mot de passe** : mot de passe (visible uniquement à la création)
   - **Employé lié** : sélectionner un employé existant dans la liste
   - **Rôle** : choisir parmi les 6 rôles disponibles
4. Cliquer **Enregistrer utilisateur**.

### 3.2 Modification d'un compte

1. Cliquer sur l'icône **Modifier** (crayon bleu) à côté de l'utilisateur.
2. Modifier les champs souhaités (laisser le mot de passe vide pour ne pas le changer).
3. Cliquer **Enregistrer utilisateur**.

> ⚠️ **Restriction** : le rôle d'un administrateur ne peut pas être modifié.

### 3.3 Suppression d'un compte

1. Cliquer sur l'icône **Supprimer** (poubelle rouge).
2. Confirmer la suppression dans la boîte de dialogue.

> ⚠️ **Restrictions** :
> - Un administrateur **ne peut pas supprimer son propre compte**.
> - Impossible de supprimer le **dernier compte administrateur**.

### 3.4 Connexion

1. Lancer `python main.py`.
2. Saisir un **nom d'utilisateur** et un **mot de passe**.
3. Cliquer sur **Se connecter**.
4. Le **tableau de bord** s'affiche selon le rôle connecté.
5. Utiliser **Déconnexion** en haut à droite pour changer de compte.

---

## 4. Navigation dans l'application

Le menu latéral (NavigationRail) affiche uniquement les modules autorisés pour votre rôle :

| Module | Description | CRUD | Rôles autorisés |
|--------|-------------|------|-----------------|
| **Tableau de bord** | Indicateurs HSE (incidents, risques, actions, formations) | Lecture | Tous |
| **Incidents** | Déclarer, modifier, supprimer un incident, ajouter une victime, pièces jointes | Complet | opérateur, responsable_hse, superviseur, admin |
| **Actions** | Créer, modifier, supprimer, mettre à jour statut, clôturer une action corrective | Complet | responsable_hse, superviseur, admin |
| **Risques** | Identifier, modifier, supprimer un risque (niveau calculé automatiquement) | Complet | responsable_hse, inspecteur, admin |
| **Inspections** | Enregistrer, modifier, supprimer une inspection et lier un risque | Complet | inspecteur, responsable_hse, admin |
| **Employés** | Ajouter, modifier, supprimer du personnel | Complet | admin, responsable_hse |
| **Sites** | Ajouter, modifier, supprimer des sites industriels | Complet | admin, responsable_hse |
| **Équipements** | Ajouter, modifier, supprimer des équipements par site | Complet | admin, responsable_hse |
| **Maintenances** | Enregistrer, modifier, supprimer les maintenances d'équipement | Complet | admin, responsable_hse |
| **Formations** | Ajouter, modifier, supprimer des formations et inscriptions employés | Complet | admin, responsable_hse |
| **Rapports** | Consulter les indicateurs et exporter un rapport `.txt` | Lecture + Export | auditeur, responsable_hse, admin |
| **Utilisateurs** | Gérer les comptes, mots de passe et rôles | Complet | admin uniquement |

> Chaque table affiche des boutons **Modifier** (crayon bleu) et **Supprimer** (poubelle rouge) sur chaque ligne.  
> La suppression est précédée d'une **boîte de confirmation** sur tous les modules.

---

## 5. Scénario métier complet (cycle HSE)

### Étape 1 — Déclarer un incident (Opérateur)

1. Se connecter avec `jkabongo` / `operateur123`.
2. Aller dans **Incidents**.
3. Remplir : date, heure, type, lieu, description, gravité, équipement.
4. Cliquer **Enregistrer incident**.
5. Optionnel : aller dans l'onglet **Liste & Détails**, sélectionner un incident, renseigner une victime et cliquer **Ajouter victime**.
6. Optionnel : cliquer sur l'icône **Upload** pour ajouter une pièce jointe.

> Si la gravité est **élevée** ou **critique**, une alerte HSE s'affiche.

### Étape 2 — Créer une action corrective (Responsable HSE)

1. Se connecter avec `hse.manager` / `hse123`.
2. Aller dans **Actions**.
3. Remplir la description, l'incident lié, le responsable, l'échéance.
4. Cliquer **Créer action**.

### Étape 3 — Mettre à jour ou clôturer l'action (Superviseur)

1. Se connecter avec `superviseur` / `sup123`.
2. Aller dans **Actions**.
3. Sélectionner le statut souhaité dans le dropdown, puis cliquer **Mettre à jour statut**.
4. Ou saisir un **commentaire de clôture** et cliquer **Clôturer action**.

### Étape 4 — Modifier ou supprimer un enregistrement

1. Dans n'importe quel module (Incidents, Actions, Risques, etc.), cliquer sur le bouton **Modifier** (crayon bleu) d'une ligne.
2. Le formulaire se pré-remplit avec les données existantes.
3. Modifier les champs souhaités et cliquer **Enregistrer**.
4. Pour supprimer, cliquer sur le bouton **Supprimer** (poubelle rouge).

### Étape 5 — Générer un rapport (Auditeur)

1. Se connecter avec `auditeur` / `audit123`.
2. Aller dans **Rapports**.
3. Consulter les indicateurs.
4. Cliquer **Exporter rapport (.txt)** → fichier dans `HSE_systeme/exports/rapport_hse.txt`.

---

## 6. Architecture technique (rappel)

```
Views (Flet)  →  Services  →  Protocols  →  Repositories  →  SQLite
                     ↕
                  Models (DTO)
```

- Les **vues** n'accèdent jamais directement à SQLite.
- Toute la logique métier passe par les **services**.
- La persistance est assurée par les **repositories**.

---

## 7. Structure des fichiers du projet

```
HSE_systeme/
├── Models/           # DTO typés (14 entités)
├── Services/         # Logique métier + protocols.py + utils.py
├── Repositories/     # Accès SQLite (DAO)
├── Views/            # Interface Flet (CRUD complet)
├── uploads/          # Pièces jointes
├── exports/          # Rapports exportés
├── database.db       # Base SQLite (générée)
├── main.py           # Point d'entrée + injection de dépendances
└── requirements.txt
```

---

## 8. Premiers pas

Au premier lancement, la base de données est vide. Pour commencer à utiliser l'application :

1. Connectez-vous avec le premier compte **admin** créé (ou passez directement à l'étape 2 si vous démarrez).
2. Allez dans **Employés** → ajoutez du personnel.
3. Allez dans **Utilisateurs** → créez des comptes en liant les employés.
4. Renseignez les **Sites** et **Équipements**.
5. Vous pouvez alors déclarer des **Incidents**, créer des **Actions**, identifier des **Risques**, planifier des **Inspections**, etc.

---

## 9. Dépannage

| Problème | Solution |
|----------|----------|
| `ModuleNotFoundError: flet` | Exécuter `pip install -r requirements.txt` |
| Identifiants refusés | Vérifier le nom d'utilisateur et le mot de passe ; un admin doit d'abord créer les comptes (section 3.1) |
| Menu incomplet | Normal : l'accès dépend du **rôle** connecté |
| Réinitialiser la base | Supprimer `database.db` puis relancer l'application (les données fictives ne sont plus générées) |
| `TypeError: run() missing positional argument` | Vérifier que `main.py` utilise `ft.run(app_main)` (pas `ft.app()`) |
| `Unknown control: FilePicker` | Flet 0.85+ : FilePicker est un Service, ne pas l'ajouter à `page.overlay` |
| `Tab.__init__() got unexpected keyword` | Flet 0.85+ : utiliser `ft.Tab(label=...)` et `ft.TabBar` + `ft.TabBarView` |

---

## 10. Sections à venir (mises à jour futures)

- [x] Upload de pièces jointes depuis l'interface
- [x] CRUD complet sur tous les modules (Modifier + Supprimer)
- [x] Gestion des comptes utilisateurs (Création, Modification, Suppression)
- [x] Restrictions admin (auto-suppression, modification rôle admin, dernier admin)
- [x] Confirmation avant suppression sur tous les modules
- [x] Plus de données fictives au lancement
- [ ] Diagrammes UML intégrés à la documentation
- [ ] Fiche projet complète (Partie 1 du guide POO)
- [ ] Script de démonstration vidéo (< 6 min)

---

*Dernière mise à jour : Session 5 — 2026-07-03 — Gestion utilisateurs + restrictions admin + confirmations + seed data supprimée*
