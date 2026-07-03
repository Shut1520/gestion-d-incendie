# Mémoire de session — Projet HSE POO Python

> Fichier de continuité entre sessions de travail.  
> **Mettre à jour ce fichier à chaque fin de session.**

---

## Identité du projet

| Champ | Valeur |
|-------|--------|
| **Nom** | HSE Système |
| **Dossier code** | `HSE_systeme/` |
| **Sigle** | HSE Management System |
| **Étudiante** | FANSAK à FANSAK Lucrece |
| **Niveau** | L2 Maintenance et Génie Industriel — ULC-Icam |
| **Cours** | Analyse Informatique / POO Python |
| **Enseignant** | M. KALOMBO Oscar |
| **Année** | 2025–2026 |
| **Stack imposée** | Python · Flet · SQLite |
| **Architecture imposée** | Clean / Hexagonale (Models → Services → Repositories → Views) |

---

## État d'avancement global

| Phase | Statut | Commentaire |
|-------|--------|-------------|
| Phase 0 — Cadrage | **Terminé** | Docs + équipe (3 membres) définie |
| Phase 1 — Fiche Projet | Non commencé | |
| Phase 2 — UML | **Partiel** | Classes implémentées, diagrammes images à produire |
| Phase 3 — SQLite | **Terminé** | 14 tables + seed data |
| Phase 4 — Backend Python | **Terminé** | Models, Protocols, Repositories, Services |
| Phase 5 — Interface Flet | **Terminé** | Login, dashboard, 11 modules, CRUD complet |
| Phase 6 — Transversal | **Terminé** | Pièces jointes, victimes, CRUD complet tous modules |
| Phase 7 — Tests MVP | **Terminé** | Tests backend + UI validés, compatibilité Flet 0.85.3 |
| Phase 8 — PPT | Non commencé | |
| Phase 9 — Vidéo | Non commencé | |
| Phase 10 — Remise | Non commencé | |

**Niveau actuel :** Phase 7 terminée — MVP fonctionnel avec CRUD complet. UML/PPT/vidéo restants.

---

## Équipe (3 membres)

| Membre | Rôle |
|--------|------|
| FANSAK à FANSAK Lucrece | Chef de projet — Architecture, Services, doc |
| [Membre 2 — à compléter] | Backend — Repositories, SQLite |
| [Membre 3 — à compléter] | Frontend — Views Flet |

## Dernière session

| Champ | Valeur |
|-------|--------|
| **Date** | 2026-07-03 |
| **Durée estimée** | — |
| **Travail effectué** | Session 4 : corrections compatibilité Flet 0.85.3, fix architecture AuthService, CRUD complet tous modules, design amélioré |
| **Prochaine action** | Diagrammes UML, fiche projet, PPT, vidéo |

---

## Décisions prises

| # | Décision | Raison | Date |
|---|----------|--------|------|
| 1 | Utiliser **SQLite** (pas MySQL) | Imposé par le guide POO Python | 2026-07-02 |
| 2 | Reprendre le MCD/MCD du document d'analyse comme base | Déjà validé dans le travail d'analyse informatique | 2026-07-02 |
| 3 | Nom du dossier code : **`HSE_systeme`** (affichage « HSE Système ») | Compatibilité imports Python | 2026-07-03 |
| 4 | MVP complet (14 tables) | Demande utilisateur | 2026-07-03 |
| 5 | Équipe de 3 (1 nom + 2 placeholders) | Consigne utilisateur | 2026-07-03 |
| 6 | `hash_password` dans `Services/utils.py` (pas dans `DatabaseManager`) | Respect architecture en couches — Services ne doit pas importer Repositories | 2026-07-03 |
| 7 | `next_incident_reference` basé sur `MAX(id_incident)` (pas `COUNT(*)`) | Évite les doublons UNIQUE après suppression | 2026-07-03 |
| 8 | FilePicker utilisé comme Service async (pas dans `page.overlay`) | Flet 0.85.3 : FilePicker est un Service, `pick_files()` est async | 2026-07-03 |
| 9 | `ft.run(app_main)` au lieu de `ft.app(target=main)` | `ft.app()` déprécié depuis Flet 0.80.0 | 2026-07-03 |
| 10 | CRUD complet avec boutons Modifier/Supprimer dans chaque table | Demande utilisateur — tous les modules doivent supporter Create/Read/Update/Delete | 2026-07-03 |

---

## Points techniques à retenir

### Architecture obligatoire

```
main.py
  └── instancie SQLiteXxxRepository(db_path)
        └── injecte dans XxxService(repository)
              └── injecte dans XxxView(service, page)
                    └── page.add(view.build())
```

**Interdit :** `import sqlite3` dans un fichier du dossier `Views/`.
**Interdit :** `from Repositories...` dans un fichier du dossier `Services/` (sauf `main.py` pour l'injection).
**Résolu :** `hash_password` est dans `Services/utils.py`, pas dans `Repositories/sqlite_base.py`.

### Typage obligatoire

```python
from typing import Protocol

class IIncidentRepository(Protocol):
    def get_all(self) -> list[IncidentDTO]: ...
    def save(self, incident: IncidentDTO) -> bool: ...
```

### Rôles utilisateurs prévus

| Rôle (BDD) | Capacités principales |
|------------|----------------------|
| `operateur` | Déclarer incidents |
| `responsable_hse` | Alertes, actions correctives, planification |
| `superviseur` | Validation clôture actions |
| `inspecteur` | Rapports d'inspection |
| `auditeur` | Consultation rapports / exports |
| `admin` | Gestion utilisateurs |

### Tables SQLite (14 tables)

```
employe ──► utilisateur
site ──► equipement ──► maintenance
utilisateur ──► incident ──► victime
                          └──► piece_jointe
                          └──► action_corrective ◄── risque
inspection ──► inspection_risque ◄── risque
employe ──► employe_formation ◄── formation
```

### Énumérations importantes (du script SQL)

```sql
-- incident.gravite
'faible' | 'moyenne' | 'elevee' | 'critique'

-- incident.statut
'ouvert' | 'en_cours' | 'ferme'

-- risque.probabilite / gravite
'faible' | 'moyenne' | 'elevee'

-- action_corrective.statut
'planifie' | 'en_cours' | 'termine'

-- inspection.resultat
'conforme' | 'non_conforme' | 'a_verifier'
```

### Compatibilité Flet 0.85.3 (points critiques)

| Ancienne API | Nouvelle API (0.85.3) |
|---|---|
| `ft.app(target=main)` | `ft.run(app_main)` — `ft.app()` déprécié depuis v0.80 |
| `ft.padding.symmetric(h, v)` | `ft.Padding(left=h, top=v, right=h, bottom=v)` |
| `ft.Tab(text=...)` | `ft.Tab(label=...)` — paramètre `text` supprimé |
| `ft.Tabs(tabs=[...])` | `ft.Tabs(content=ft.Column([ft.TabBar(...), ft.TabBarView(...)]), length=N)` |
| `ft.Center(content=...)` | `ft.Container(content=..., alignment=ft.alignment.Alignment(0, 0))` — classe supprimée |
| `ft.FilePicker(on_result=cb)` | Service async : `await fp.pick_files()` via `page.run_task()` |
| `page.overlay.append(fp)` | FilePicker est un Service, ne pas ajouter à overlay |

### Pattern CRUD dans les vues

```python
# Chaque vue de module a :
self._editing_id: int | None = None

def _edit_xxx(self, xxx_id: int) -> None:
    # 1. Récupérer l'entité depuis le service
    # 2. Pré-remplir le formulaire
    # 3. Définir self._editing_id = xxx_id

def _delete_xxx(self, xxx_id: int) -> None:
    # 1. Appeler service.remove(xxx_id)
    # 2. Rafraîchir la table

def _save(self, _event) -> None:
    # Utiliser self._editing_id comme id_xxx (None = création, int = modification)
    # Après succès, remettre self._editing_id = None
```

### Jeu de données test (fourni dans le doc d'analyse)

- Employé : KABONGO Jean (Opérateur, Production)
- Utilisateur : `jkabongo` / rôle `operateur`
- Site : Site Principal, Kinshasa, RDC
- Équipement : Presse #1, Atelier A
- Incident : `INC-2025-0001`, accident, gravité par défaut
- Action corrective : nettoyage sol + panneau, statut `en_cours`

---

## Arborescence cible du code

```
HSE_systeme/                    ← dossier code (nom projet HSE Système)
├── Models/
│   ├── __init__.py
│   ├── enums.py               ← énumérations (Gravité, Statut, Rôle, etc.)
│   ├── employe.py
│   ├── utilisateur.py
│   ├── incident.py
│   ├── risque.py
│   ├── action_corrective.py
│   └── ... (autres DTO)
├── Services/
│   ├── __init__.py
│   ├── protocols.py           ← interfaces Protocol (IAuthRepository, etc.)
│   ├── utils.py               ← utilitaires (hash_password)
│   ├── auth_service.py
│   ├── incident_service.py
│   └── ... (autres services)
├── Repositories/
│   ├── __init__.py
│   ├── sqlite_base.py         ← connexion + init tables + seed data
│   ├── sqlite_incident_repo.py
│   └── ... (autres repos)
├── Views/
│   ├── __init__.py
│   ├── login_view.py
│   ├── app_shell.py           ← shell principal + NavigationRail
│   ├── module_views.py        ← 11 vues de modules (CRUD complet)
│   ├── components.py          ← composants UI réutilisables
│   └── service_container.py   ← conteneur d'injection de dépendances
├── uploads/
├── exports/
├── database.db                  ← généré au 1er lancement
└── main.py                      ← point d'entrée (ft.run(app_main))
```

---

## Cas d'utilisation prioritaires (pour UML + MVP)

1. **UC01** — Se connecter / Se déconnecter
2. **UC02** — Déclarer un incident
3. **UC03** — Consulter la liste des incidents
4. **UC04** — Créer une action corrective (Responsable HSE)
5. **UC05** — Clôturer une action (Superviseur)
6. **UC06** — Enregistrer un risque
7. **UC07** — Saisir un rapport d'inspection
8. **UC08** — Générer un rapport HSE

---

## Fichiers de référence dans le workspace

| Fichier | Contenu |
|---------|---------|
| `Documentations/Travail_informatique (3).pdf` | Analyse complète : MCC, MCT, MCD, MLD, script SQL MySQL |
| `Documentations/Guide du Projet POO Python.pdf` | Contraintes POO, architecture, livrables, critères d'évaluation |
| `explication_projet.md` | Synthèse objectifs et résultats attendus |
| `progression.md` | Liste détaillée des tâches par phase |
| `guide_utilisation.md` | Guide utilisateur (enrichi progressivement) |
| `HSE_systeme/` | Code source complet de l'application |

---

## Pièges et rappels importants

- **Pénalité −5/20** si le code principal est généré par LLM — concevoir l'architecture soi-même.
- **5 lignes max** par section de la Fiche Projet (sauf difficultés).
- **Vidéo < 6 minutes** — respecter strictement le découpage temporel.
- Le document d'analyse utilise **MySQL** ; le projet POO exige **SQLite** → adapter les types (`ENUM` → `CHECK` ou `TEXT`, `AUTO_INCREMENT` → `AUTOINCREMENT`, etc.).
- Chaque dossier Python doit avoir un **`__init__.py`** qui expose les classes publiques.
- Pas de fonctions globales métier : tout dans des classes typées.

---

## Journal des sessions

### Session 1 — 2026-07-02
- Lecture et analyse des deux documents PDF
- Création de `explication_projet.md`, `progression.md`, `mémoire.md`

### Session 2 — 2026-07-03
- Création MVP complet dans `HSE_systeme/`
- 14 tables SQLite + seed data + 6 comptes démo
- Architecture POO complète (Models, Services, Protocols, Repositories, Views)
- Interface Flet avec 11 modules et contrôle d'accès par rôle
- `guide_utilisation.md` créé (v1)
- Smoke tests backend validés

### Session 3 — 2026-07-03
- Conception et implémentation de l'interface graphique de gestion des pièces jointes et victimes dans les incidents
- Refactoring de l'écran Incidents en onglets (Saisie vs Consultation interactive)
- Intégration du FilePicker de Flet et du système d'ouverture de fichier local (`os.startfile`)
- **Prochaine session :** tests UI manuels, UML, fiche projet, PPT, vidéo

### Session 4 — 2026-07-03
- **Analyse complète du projet** : lecture de tous les fichiers (Models, Services, Repositories, Views, main.py)
- **Corrections compatibilité Flet 0.85.3** :
  - `ft.app()` → `ft.run(app_main)` (API dépréciée)
  - `ft.padding.symmetric()` → `ft.Padding(left=, top=, right=, bottom=)`
  - `ft.Tab(text=)` → `ft.Tab(label=)`
  - `ft.Tabs(tabs=[...])` → `ft.Tabs(content=ft.Column([ft.TabBar(...), ft.TabBarView(...)]), length=N)`
  - `ft.Center` → `ft.Container(alignment=ft.alignment.Alignment(0, 0))`
  - `ft.FilePicker(on_result=...)` + `page.overlay.append()` → Service async avec `page.run_task()` et `await pick_files()`
- **Correction architecture** : `hash_password` déplacé de `Repositories.sqlite_base` vers `Services/utils.py` — `AuthService` ne dépend plus de la couche Repositories
- **Correction bug `int(None)`** dans `FormationModuleView._inscrire()` — ajout guard sur dropdowns vides
- **Correction `next_incident_reference`** : `COUNT(*) + 1` → `MAX(id_incident) + 1` (évite doublons UNIQUE après suppression)
- **CRUD complet** sur tous les modules :
  - `components.py` : `data_table()` enrichi avec paramètres `on_edit` et `on_delete` (boutons crayon/poubelle)
  - `module_views.py` : méthodes `_edit_*` et `_delete_*` ajoutées pour chaque module (Incidents, Actions, Risques, Inspections, Employés, Sites, Équipements, Maintenances, Formations)
  - `_editing_id` ajouté à chaque vue pour le mode édition (pré-remplissage du formulaire)
- **Tests validés** : imports OK, syntaxe OK, CRUD backend OK (Create/Read/Update/Delete), lancement Flet OK
- **Prochaine session :** diagrammes UML, fiche projet, PPT, vidéo

<!-- Ajouter une entrée ici à chaque nouvelle session -->

---

## Questions en suspens

- [x] Nom final du dossier projet → **`HSE_systeme`**
- [x] Travail en équipe ou solo ? → **Solo, documenté comme équipe de 3**
- [x] Périmètre exact du MVP → **Complet (14 tables)**
- [x] Gestion des mots de passe → **Hash SHA-256**
- [x] Stockage des pièces jointes → **`uploads/` (service et interface UI intégrée)**

---

## Commandes utiles (à utiliser pendant le dev)

```bash
# Installer Flet
pip install flet

# Lancer l'application (depuis HSE_systeme/)
python main.py

# Smoke test backend
python -c "from pathlib import Path; from main import ApplicationBootstrap; s=ApplicationBootstrap(Path('.')).build_services(); print(s.auth.login('admin','admin123'))"

# Inspecter la base SQLite
sqlite3 database.db ".tables"
sqlite3 database.db "SELECT * FROM incident;"
```

---

## Checklist rapide avant remise

- [x] Architecture en couches respectée (grep : pas de sqlite3 dans Views/)
- [x] CRUD complet sur tous les modules (Modifier + Supprimer)
- [x] Compatibilité Flet 0.85.3 validée
- [ ] Typage complet (mypy ou relecture manuelle)
- [ ] Tous les diagrammes UML exportés en images
- [ ] PPT complet (7 slides minimum)
- [ ] Vidéo < 6 min avec démo live
- [ ] Fiche Projet remplie
- [x] `database.db` avec données de test
