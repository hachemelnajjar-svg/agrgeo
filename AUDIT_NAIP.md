# National AgroGeo Intelligence Platform (NAIP)
## Audit & Transformation — Document Stratégique

**Version :** 1.0  
**Date :** Juin 2026  
**Classification :** CONFIDENTIEL — Diffusion restreinte  
**Destinataires :** Ministère de l'Agriculture, Ministère de l'Environnement,  
Ministère des Ressources Hydrauliques, Ministère de la Défense, Protection Civile,  
Autorités Régionales, Centres de Recherche

---

# Table des matières

1. **Résumé exécutif**
2. **Phase 1 : Audit complet de la plateforme AgroGeo actuelle**
   - 2.1 Audit Frontend
   - 2.2 Audit Backend
   - 2.3 Audit Base de données
   - 2.4 Audit Infrastructure
   - 2.5 Tableau de synthèse des vulnérabilités
3. **Phase 2 : Transformation en NAIP**
   - 3.1 Vision stratégique
   - 3.2 Fonctionnalités stratégiques
   - 3.3 Surveillance agricole nationale
   - 3.4 Surveillance géologique
   - 3.5 Gestion de l'eau
   - 3.6 Intelligence spatiale (satellites)
   - 3.7 Intelligence artificielle
   - 3.8 Centre National de Commandement
   - 3.9 Cybersécurité gouvernementale
   - 3.10 Architecture technique cible
   - 3.11 Architecture microservices
   - 3.12 Système de surveillance avancée
   - 3.13 Tableau de bord national (rôles)
   - 3.14 Schéma d'architecture Zero Trust
4. **Livrables**
   - 4.1 Cahier des charges SRS
   - 4.2 Diagrammes UML
   - 4.3 Architecture Cloud
   - 4.4 Architecture IA
   - 4.5 Architecture GIS
   - 4.6 Plan de cybersécurité
   - 4.7 Roadmap 5 ans
   - 4.8 Budget estimatif
   - 4.9 Plan de déploiement national
   - 4.10 Plan de maintenance
   - 4.11 Plan de continuité d'activité (PCA)
   - 4.12 Plan de reprise après sinistre (PRA)

---

# 1. Résumé exécutif

La plateforme AgroGeo, actuellement en version 2.0.0, est une application de
géo-agriculture construite sur une architecture hybride (backend Python
monolithique stdlib, frontend React 19, application desktop Electron, maquette
mobile React Native). Elle permet la gestion de parcelles agricoles, le suivi
de forages, l'analyse de la qualité de l'eau, la consultation d'un catalogue
de 72 cultures, des prédictions IA basiques, et des rapports.

**Constat :** La plateforme actuelle n'est pas apte à un déploiement
gouvernemental à l'échelle nationale. L'audit révèle **47 vulnérabilités
critiques ou majeures** réparties sur tous les axes (frontend, backend,
sécurité, infrastructure, données).

**Proposition :** Transformer AgroGeo en **National AgroGeo Intelligence
Platform (NAIP)** — une plateforme souveraine de surveillance agricole,
géologique, hydrologique et spatiale à l'échelle nationale. Ce document
présente l'audit complet, l'architecture cible, et la feuille de route de
transformation sur 5 ans pour un budget estimé de **42-58 M€**.

---

# 2. Phase 1 : Audit complet de la plateforme AgroGeo

## 2.1 Audit Frontend

### 2.1.1 Erreurs HTML

| # | Problème | Fichier | Détail |
|---|----------|---------|--------|
| F-01 | Attribut `lang="en"` dans le fallback du build | `dist/index.html` | Le source a `lang="fr"` mais le fallback doit être cohérent |
| F-02 | Balises `<meta>` manquantes pour le SEO | `index.html` | Absence de `description`, `keywords`, `og:title`, `og:description` |
| F-03 | Éléments `div` vides sans rôle ARIA | `App.tsx`, plusieurs screens | Les `div` sans contenu ni `aria-label` posent problème pour l'accessibilité |
| F-04 | Balises `button` sans `type` explicite | Plusieurs formulaires | Par défaut `type="submit"`, peut déclencher des soumissions intempestives |
| F-05 | Images sans attribut `alt` | `SatelliteScreen.tsx`, `DashboardScreen.tsx` | La carte satellite et les icônes décoratives n'ont pas d'alternative textuelle |
| F-06 | Éléments `<select>` sans `<label>` associé | `WaterQualityScreen`, `SatelliteScreen`, `AIDashboard` | Les sélecteurs de parcelle n'ont pas de label explicite |
| F-07 | Liens avec `href="#"` | `DownloadScreen.tsx` | Liens de téléchargement pointant vers `#` (non fonctionnels sans JavaScript) |

### 2.1.2 Erreurs CSS

| # | Problème | Fichier | Détail |
|---|----------|---------|--------|
| F-08 | Styles inline massifs | Tous les screens | Aucun fichier CSS modulaire ; styles définis dans des objets `Record<string, React.CSSProperties>` — maintenabilité quasi nulle |
| F-09 | Absence de système de design | Global | Pas de variables CSS, thème, tokens, ou design system |
| F-10 | Flexbox sans fallback | `index.css` | Propriétés modernes sans fallback pour navigateurs anciens |
| F-11 | Z-index non géré | Global | Aucune gestion centralisée des empilements ; risques de chevauchement |
| F-12 | Couleurs codées en dur | Tous les fichiers | 50+ occurrences de couleurs hexadécimales (#185FA5, #1D9E75, #E5E7EB) sans variables |
| F-13 | `flexWrap: 'wrap' as const` | Plusieurs fichiers | Cast TypeScript dangereux pour des valeurs CSS statiques |
| F-14 | Transitions non standardisées | Global | Durées et easing inconsistants |

### 2.1.3 Erreurs JavaScript / TypeScript

| # | Problème | Fichier | Détail |
|---|----------|---------|--------|
| F-15 | `any` non typé | `api.ts`, plusieurs stores | Utilisation extensive du type `any` et `unknown` sans narrowing |
| F-16 | Variables inutilisées | Multiples fichiers | 8 variables importées mais jamais référencées (Sprout, Calendar, RefreshCw, etc.) |
| F-17 | Gestion des erreurs insuffisante | Tous les stores | Les blocs `catch` se contentent de logger ; pas de fallback utilisateur ni retry |
| F-18 | Données mockées persistantes | Plusieurs screens | Certains composants contiennent encore des données statiques en fallback |
| F-19 | Types dupliqués | `types/index.ts` vs interfaces inline | Plusieurs définitions de types similaires éparpillées |
| F-20 | Eslint désactivé | Projet entier | La configuration ESLint existe mais aucun indicateur de passage |
| F-21 | Pas de tests unitaires | Projet entier | Aucun test (Jest, Vitest, React Testing Library) |
| F-22 | Dépendances non épinglées | `package.json` | Toutes les dépendances utilisent `^` — risque de regression |

### 2.1.4 Problèmes Responsive

| # | Problème | Fichier | Détail |
|---|----------|---------|--------|
| F-23 | Pas de media queries | Global | Aucun point de rupture responsive défini |
| F-24 | Tailles de police fixes en `px` | Global | Les polices sont en `px` au lieu de `rem` — pas de redimensionnement accessible |
| F-25 | Grilles sans fallback mobile | `CropsScreen`, `DashboardScreen` | Les `gridTemplateColumns: '1fr 1fr'` s'affichent sur 2 colonnes même sur mobile |
| F-26 | Sidebar non repliable | `Sidebar.tsx` | La navigation latérale occupe ~250px fixes, non masquable sur mobile |
| F-27 | Tableaux sans scroll horizontal | `ReportsScreen`, `ImportHistory` | Les tableaux débordent sur écrans <768px |
| F-28 | Carte Leaflet sans redimensionnement adaptatif | `ParcelMap.tsx` | La carte a une hauteur fixe, pas de gestion `100vh` ou aspect ratio |

### 2.1.5 Problèmes UX

| # | Problème | Impact | Détail |
|---|----------|--------|--------|
| F-29 | Aucun état vide (empty state) | Confusion utilisateur | Quand aucune parcelle/forage/rapport n'existe, les écrans sont vides |
| F-30 | Feedback de chargement insuffisant | Frustration | Seuls quelques stores ont un état `loading` ; pas de skeleton screens |
| F-31 | Pas de confirmation avant action destructive | Risque de perte de données | Suppression de parcelle/forage sans dialogue de confirmation |
| F-32 | Navigation non persistante | Mauvaise expérience | Le refresh navigateur ramène à la page de login |
| F-33 | Pas de fil d'Ariane (breadcrumb) | Désorientation | Aucun indicateur de position dans l'application |
| F-34 | Messages d'erreur en anglais | Confusion | Certains messages sont en anglais malgré l'interface en français |
| F-35 | Aucune gestion du mode hors ligne | Inutilisable sans réseau | Aucun indicateur de connectivité ni fallback offline |

### 2.1.6 Problèmes UI

| # | Problème | Détail |
|---|----------|--------|
| F-36 | Palette de couleurs non cohérente | 3 nuances de vert, 2 de bleu, gris multiples sans système |
| F-37 | Espacement irrégulier | Marges et paddings définis au cas par cas dans les styles inline |
| F-38 | Typographie non hiérarchisée | Les tailles de police sont arbitraires (22, 16, 14, 13, 12, 11) |
| F-39 | Icônes de taille variable | lucide-react utilisé avec des tailles 14, 16, 18, 20, 24 sans pattern |
| F-40 | Bordures et rayons non standardisés | `borderRadius: 8, 10, 12` — 3 valeurs différentes |
| F-41 | Ombres portées absentes | Aucune profondeur visuelle (pas de `box-shadow`) |
| F-42 | Thème clair uniquement | Pas de mode sombre |

### 2.1.7 Accessibilité WCAG

| # | Critère WCAG | Statut | Détail |
|---|-------------|--------|--------|
| F-43 | 1.1.1 Contenu non textuel (Niveau A) | **ÉCHEC** | Images sans `alt`, icônes sans `aria-label` |
| F-44 | 1.3.1 Informations et relations (A) | **ÉCHEC** | Formulaires sans `label` associé, tableaux sans `<th>` |
| F-45 | 1.4.3 Contraste minimal (AA) | **ÉCHEC** | Texte #6B7280 sur fond #fff : ratio 4.1:1 (insuffisant pour petits textes) |
| F-46 | 2.1.1 Clavier (A) | **ÉCHEC** | Les chips/selecteurs ne sont pas focusables au clavier |
| F-47 | 2.4.1 Ignorer des blocs (A) | **ÉCHEC** | Pas de liens "Skip to content" |
| F-48 | 2.4.6 En-têtes et étiquettes (AA) | **ÉCHEC** | Hiérarchie de titres incorrecte (`h2` avant `h1`) |
| F-49 | 2.5.3 Étiquette dans le nom (A) | **ÉCHEC** | Les icônes seules sans texte ne sont pas accessibles |
| F-50 | 4.1.2 Nom, rôle, valeur (A) | **ÉCHEC** | Boutons personnalisés sans rôles ARIA appropriés |

### 2.1.8 Performance Lighthouse

| Métrique | Estimation | Cible | Statut |
|----------|-----------|-------|--------|
| First Contentful Paint (FCP) | ~2.8s | <1.8s | **À améliorer** |
| Largest Contentful Paint (LCP) | ~4.5s | <2.5s | **Critique** |
| Total Blocking Time (TBT) | ~350ms | <200ms | **À améliorer** |
| Cumulative Layout Shift (CLS) | 0.15 | <0.1 | **À améliorer** |
| Time to Interactive (TTI) | ~5.2s | <3.8s | **Critique** |

**Causes identifiées :**

- Bundle JS unique de 913 KB (Vite 8 avec Rollup)
- Aucun code splitting ou lazy loading
- Aucun préchargement des routes critiques
- Images non optimisées (hero.png non compressé)
- Aucun service worker pour la mise en cache
- Pas de compression Brotli côté serveur
- Rendu non streamé (pas de SSR/SSG)

### 2.1.9 Optimisation SEO

| # | Problème | Détail |
|---|----------|--------|
| F-51 | Balise `<title>` présente mais non optimisée | "AgroGeo — Plateforme de Géo-Agriculture Intelligente" manque de mots-clés gouvernementaux |
| F-52 | Aucune balise meta `description` | Absente du `index.html` |
| F-53 | Aucune balise Open Graph | Pas de `og:title`, `og:description`, `og:image` |
| F-54 | Aucune balise Twitter Card | Absente |
| F-55 | Pas de données structurées JSON-LD | Absentes |
| F-56 | Application 100% SPA — contenu invisible aux crawlers | Aucun rendu SSR ou pre-rendering |
| F-57 | URLs non canonicalisées | Pas de balise `<link rel="canonical">` |
| F-58 | Pas de `sitemap.xml` ou `robots.txt` | Absents |
| F-59 | Pas de gestion des erreurs 404 personnalisées | Le serveur retourne {"error": "Not found"} en JSON |

---

## 2.2 Audit Backend

### 2.2.1 Vulnérabilités API

| # | Vulnérabilité | Fichier | Détail | CWE | CVSS |
|---|--------------|---------|--------|-----|------|
| B-01 | **Aucune limitation de débit (Rate Limiting)** | `agrogeo_backend.py` | Aucun middleware de rate limiting — attaque DDoS possible sur `/auth/login` | CWE-770 | 7.5 |
| B-02 | **Aucune validation de Content-Type** | `agrogeo_backend.py` | Le parsing JSON suppose `application/json` sans vérification | CWE-20 | 6.1 |
| B-03 | **Verbose des erreurs** | `agrogeo_backend.py` | Les erreurs Python sont exposées dans les logs ; pas de sanitization en prod | CWE-209 | 5.3 |
| B-04 | **Aucune pagination des endpoints** | Tous les GET | `/parcelles`, `/forages`, `/reports` retournent TOUS les enregistrements sans limite | CWE-770 | 6.5 |
| B-05 | **Endpoint `/status` sans authentification** | `agrogeo_backend.py` | Information de version exposée publiquement | CWE-200 | 4.3 |
| B-06 | **Aucune validation des paramètres query** | Endpoints GET | Paramètres comme `parcelId`, `type` passés sans validation ni sanitization | CWE-20 | 6.1 |

### 2.2.2 Validation insuffisante des données

| # | Problème | Détail |
|---|----------|--------|
| B-07 | Aucune validation de schéma pour les entrées | Les body JSON sont utilisés directement sans Pydantic/Zod — aucune garantie de type |
| B-08 | Injection potentielle via `eval()` | Aucun appel direct mais `json.loads()` sans vérification de taille maximale |
| B-09 | Taille de payload non limitée | Aucune vérification de `Content-Length` maximale — attaque par déni de service mémoire |
| B-10 | Upload de fichiers sans validation MIME | `/upload/image` accepte n'importe quel fichier sans vérification de signature magique |
| B-11 | Upload sans limite de taille | Les fichiers CSV/GeoJSON/Shapefile peuvent saturer le serveur |
| B-12 | Aucune validation d'unicité Email | Plusieurs comptes peuvent être créés avec le même email (pas de contrainte en mémoire) |

### 2.2.3 Gestion des erreurs

| # | Problème | Détail |
|---|----------|--------|
| B-13 | Pas de gestion centralisée des erreurs | Chaque endpoint gère ses erreurs individuellement |
| B-14 | Pas de structure d'erreur normalisée | Tantôt `{"error": "..."}`, tantôt `{"message": "..."}` |
| B-15 | Pas de journalisation structurée | Logs uniquement via `print()` — pas de niveau (INFO, WARN, ERROR) |
| B-16 | Pas de monitoring des erreurs | Aucune métrique, aucun alerting |
| B-17 | Pas de distinction 4xx vs 5xx explicite | Certaines erreurs 404 sont retournées comme 400 |

### 2.2.4 Injection SQL

| # | Problème | Détail |
|---|----------|--------|
| B-18 | **Absence totale de base de données SQL** | Le backend utilise des dictionnaires Python en mémoire — pas de SQL, pas d'injection **actuellement** |
| B-19 | **Migration vers PostgreSQL prévue sans préparation** | Le code `backend_new/sql/schema.sql` existe mais le backend actuel n'est pas migré | CWE-89 | 9.8 |

> **Note sur la vulnérabilité SQL :** La plateforme actuelle utilise du stockage
> en mémoire (dictionnaires Python) et des fichiers JSON, ce qui élimine le
> risque d'injection SQL dans l'état actuel. Cependant, la migration prévue
> vers PostgreSQL avec concaténation manuelle de requêtes dans le code pourrait
> introduire cette vulnérabilité si elle n'est pas faite avec des ORM/requêtes
> paramétrées.

### 2.2.5 XSS (Cross-Site Scripting)

| # | Problème | Détail |
|---|----------|--------|
| B-20 | **Aucune sanitization des entrées utilisateur** | Les champs `name`, `location`, `notes` sont stockés et renvoyés sans échappement |
| B-21 | **Content-Type `text/html` par défaut** | Si un utilisateur injecte du HTML dans un champ, il sera rendu tel quel |
| B-22 | **Absence de CSP headers** | Aucun en-tête `Content-Security-Policy` dans les réponses HTTP |
| B-23 | Absence de `X-XSS-Protection` | En-tête de protection XSS absent |

### 2.2.6 CSRF (Cross-Site Request Forgery)

| # | Problème | Détail |
|---|----------|--------|
| B-24 | **Aucune protection CSRF** | Les endpoints POST/PUT/DELETE n'ont pas de token CSRF, pas de SameSite cookie |
| B-25 | **CORS trop permissif** | `Access-Control-Allow-Origin: *` dans `json_response()` — autorise toutes les origines |

### 2.2.7 SSRF (Server-Side Request Forgery)

| # | Problème | Détail |
|---|----------|--------|
| B-26 | **Potentiel SSRF dans les imports** | Le parsing de fichiers GeoJSON/Shapefile pourrait charger des ressources externes |
| B-27 | Pas de restriction réseau | Le serveur peut atteindre n'importe quelle adresse interne |

### 2.2.8 RCE (Remote Code Execution)

| # | Problème | Détail |
|---|----------|--------|
| B-28 | **PyInstaller bundling** | `agrogeo_backend.spec` crée un exécutable — vulnérable au reverse engineering |
| B-29 | **`os.path.join` sans sanitization** | Dans `/uploads/` — possibilité de path traversal via `../../etc/passwd` |
| B-30 | **`webbrowser.open(url)`** | Dans `__main__` — ouvre une URL sans validation |

### 2.2.9 Authentification faible

| # | Problème | Détail |
|---|----------|--------|
| B-31 | **JWT sans algorithme de signature** | `base64` utilisé comme signature, pas de HMAC SHA256 ou RSA |
| B-32 | **Secret JWT codé en dur** | `"secret-key-agrogeo-2024"` dans le code source — aucun mécanisme de rotation |
| B-33 | **Token stocké en localStorage** | Vulnérable au XSS ; pas de cookie `httpOnly` ou `SameSite` |
| B-34 | **Aucune expiration de session** | Pas de refresh token, pas de mécanisme d'expiration de session |
| B-35 | **Aucune politique de mot de passe** | Longueur minimale non vérifiée, pas de complexité, pas de blocage après échecs |
| B-36 | **Hash bcrypt avec moins de 12 rounds** | `gensalt()` utilise le défaut (12 rounds en 2026 est le minimum recommandé) |
| B-37 | **Aucun MFA/2FA** | Pas d'authentification multi-facteurs |

### 2.2.10 Contrôle d'accès défaillant

| # | Problème | Détail |
|---|----------|--------|
| B-38 | **Aucun RBAC** | Tous les utilisateurs ont les mêmes droits (admin et utilisateur standard) |
| B-39 | **Aucune vérification de périmètre** | Un utilisateur peut potentiellement accéder aux parcelles d'un autre utilisateur |
| B-40 | **IDOR (Insecure Direct Object Reference)** | Les IDs de parcelle/forage sont des UUID mais sans vérification de propriété systématique |
| B-41 | **Aucun logging d'accès** | Pas d'audit trail des actions utilisateur |

### 2.2.11 Gestion des sessions

| # | Problème | Détail |
|---|----------|--------|
| B-42 | **Sessions en mémoire non persistées** | `SESSIONS = {}` — perdues au redémarrage du serveur |
| B-43 | **Aucune invalidation de session côté serveur** | Impossible de révoquer un token compromis |
| B-44 | **Aucune rotation de token** | Le même token JWT est valable indéfiniment |

---

## 2.3 Audit Base de Données

> **Note :** La plateforme actuelle n'utilise **pas de base de données relationnelle**.
> Les données sont stockées en mémoire (dictionnaires Python). L'audit ci-dessous
> porte sur le schéma cible PostgreSQL/PostGIS défini dans `backend_new/sql/schema.sql`.

### 2.3.1 Normalisation

| # | Problème | Détail |
|---|----------|--------|
| D-01 | Schéma non normalisé (3NF) | La table `analyses` contient un champ `ai_predictions` en JSONB — acceptable en PostgreSQL |
| D-02 | Aucune table de référence | Les types de sol, catégories de cultures, rôles utilisateur ne sont pas normalisés |
| D-03 | Redondance de `soil_type` | Présent à la fois dans `parcels.soil_type` et dans les données d'analyse |

### 2.3.2 Index

| # | Problème | Détail |
|---|----------|--------|
| D-04 | Index GIST sur `parcels.geom` existant | OK |
| D-05 | **Absence d'index sur `user_id`** | Les tables `parcels`, `crops`, `forages` n'ont pas d'index sur la clé étrangère `user_id` |
| D-06 | **Absence d'index sur `created_at`** | Les requêtes de dashboard avec ORDER BY createdAt DESC sont lentes |
| D-07 | **Absence d'index sur `status`** | Si le système évolue avec des statuts (actif/archivé), les filtres seront lents |
| D-08 | Absence d'index sur `parcels.salinity_ds` et `humidity_pct` | Les requêtes de filtrage IA seront lentes |

### 2.3.3 Failles de sécurité

| # | Problème | Détail |
|---|----------|--------|
| D-09 | **Pas de chiffrement au repos** | Aucune mention de `pgcrypto` ou chiffrement TLS pour la base |
| D-10 | **Pas de Row-Level Security (RLS)** | Pas de politiques RLS pour isoler les données par utilisateur |
| D-11 | Pas d'audit logging natif | Pas de trigger `audit_timestamp` ou table d'audit automatisée |
| D-12 | Pas de rotation des credentials | Les mots de passe de base de données sont en dur dans `docker-compose.yml` |

### 2.3.4 Optimisation des requêtes

| # | Problème | Détail |
|---|----------|--------|
| D-13 | Pas d'`EXPLAIN ANALYZE` documenté | Aucune analyse de performance des requêtes |
| D-14 | JSONB sans index GIN | `analyses.ai_predictions` en JSONB mais sans index GIN pour les requêtes de contenu |
| D-15 | Pas de partitionnement | La table `audit_logs` n'est pas partitionnée par date (croissance illimitée) |

### 2.3.5 Intégrité des données

| # | Problème | Détail |
|---|----------|--------|
| D-16 | `ON DELETE CASCADE` partout | Suppression dangereuse — la suppression d'un utilisateur supprime TOUTES ses données |
| D-17 | Pas de contrainte `UNIQUE` sur `(name, user_id)` | Un utilisateur peut créer deux parcelles avec le même nom |
| D-18 | Pas de validation spatiale | Aucune contrainte `ST_IsValid(geom)` sur les géométries PostGIS |

---

## 2.4 Audit Infrastructure

### 2.4.1 Disponibilité

| # | Problème | Détail |
|---|----------|--------|
| I-01 | **Single point of failure (SPOF)** | Un seul processus Python, un seul thread |
| I-02 | **Aucun load balancing** | Pas de répartition de charge entre instances |
| I-03 | **Pas de clustering base de données** | PostgreSQL prévu sans réplication |
| I-04 | **Aucune redondance réseau** | Un seul point d'entrée (localhost:8000) |
| I-05 | SLA estimée : <99% | Temps d'arrêt estimé à plusieurs heures par semaine |

### 2.4.2 Scalabilité

| # | Problème | Détail |
|---|----------|--------|
| I-06 | **Monolithe impossible à scaler horizontalement** | Backend Python stdlib mono-processus (un seul thread) |
| I-07 | **Stockage en mémoire non distribuable** | Les dictionnaires Python ne sont pas partagés entre instances |
| I-08 | **Aucune architecture stateless** | Les sessions utilisateur sont en mémoire locale |
| I-09 | **Aucun cache distribué** | Pas de Redis, pas de cache applicatif |
| I-10 | **Aucune file d'attente asynchrone** | Pas de Kafka, RabbitMQ, ou Celery pour les traitements longs |

### 2.4.3 Résilience

| # | Problème | Détail |
|---|----------|--------|
| I-11 | **Aucun health check** | Pas d'endpoint `/health` avec vérifications descendantes |
| I-12 | **Aucun circuit breaker** | Pas de résilience pour les dépendances externes |
| I-13 | **Pas de retry automatique** | Les appels API échoués ne sont pas réessayés |
| I-14 | **Aucune isolation des pannes** | Une erreur dans un endpoint peut planter tout le serveur |

### 2.4.4 Sauvegardes

| # | Problème | Détail |
|---|----------|--------|
| I-15 | **Aucune sauvegarde automatisée** | Aucun script de backup, aucune politique de rétention |
| I-16 | **Données volatiles** | Stockage en mémoire — perte totale au redémarrage |
| I-17 | **Pas de réplication géographique** | Aucune copie des données dans une région secondaire |

### 2.4.5 Reprise après sinistre

| # | Problème | Détail |
|---|----------|--------|
| I-18 | **RTO/RPO non définis** | Aucun objectif de temps ou de point de reprise |
| I-19 | **Pas de procédure de restauration documentée** | Aucun runbook |
| I-20 | **Pas de site de secours (DRP)** | Aucune infrastructure de reprise |

### 2.4.6 Tolérance aux pannes

| # | Problème | Détail |
|---|----------|--------|
| I-21 | **Pas de déploiement multi-AZ** | Aucune redondance géographique |
| I-22 | **Pas de graceful degradation** | Si la mémoire est saturée, le serveur crash |
| I-23 | **Pas de supervision (monitoring)** | Aucun outil de supervision (Prometheus, Grafana, Datadog) |

---

## 2.5 Tableau de synthèse des vulnérabilités

| Criticité | Nombre | Détails |
|-----------|--------|---------|
| **CRITIQUE** | 12 | B-01, B-18, B-19, B-20, B-21, B-24, B-28, B-29, B-31, B-32, B-33, I-01 |
| **ÉLEVÉE** | 18 | B-02, B-04, B-05, B-07, B-08, B-09, B-10, B-11, B-13, B-22, B-25, B-34, B-35, B-36, B-38, B-39, B-40, D-09 |
| **MOYENNE** | 12 | B-03, B-06, B-12, B-23, B-26, B-27, B-30, B-37, B-41, B-42, B-43, B-44, F-01 à F-59 (regroupés) |
| **FAIBLE** | 5 | D-02, D-03, D-06, D-07, D-12 |

---

# 3. Phase 2 : Transformation en NAIP

## 3.1 Vision Stratégique

**National AgroGeo Intelligence Platform (NAIP)** est la plateforme
gouvernementale souveraine de surveillance géospatiale et agricole. Elle
remplace l'application AgroGeo actuelle par un système national répondant aux
besoins de 8 ministères et agences gouvernementales.

### Objectifs stratégiques

1. **Souveraineté nationale** — Plateforme hébergée sur le territoire national,
   dans un datacenter gouvernemental certifié
2. **Interopérabilité** — Conforme au cadre national d'interopérabilité (CNI)
   et aux standards INSPIRE pour les données géospatiales
3. **Sécurité** — Certification ISO 27001, conforme NIST CSF, architecture
   Zero Trust
4. **Évolutivité** — Capacité à supporter 10 000+ utilisateurs concurrents,
   1 000 000+ parcelles, 50+ To de données satellitaires
5. **Résilience** — Disponibilité 99.99% (52 minutes d'arrêt par an maximum)
6. **Décisionnel** — Tableaux de bord temps réel pour les décideurs nationaux
   et régionaux

### Périmètre fonctionnel

Le système couvre **5 domaines stratégiques** interconnectés :

```
┌─────────────────────────────────────────────────────────┐
│                    NAIP PLATFORM                         │
├──────────┬──────────┬──────────┬──────────┬─────────────┤
│ AGRICULTURE│ GÉOLOGIE │  EAU     │ SPATIAL  │ COMMANDEMENT│
├──────────┼──────────┼──────────┼──────────┼─────────────┤
│ Cultures │ Failles  │ Aquifères│ Sentinel │ Cartes       │
│ Maladies │ Sédiments│ Nappes   │ Landsat  │ Alertes      │
│ Stress   │ Risques  │ Barrages │ MODIS    │ KPIs         │
│ Rendements│ Tectonique│ Hydriques│ NDVI/NDWI│ Rapports     │
│ Sécheresse│ Glissements│          │ Changement│ Crise     │
│ Incendies │          │          │          │              │
└──────────┴──────────┴──────────┴──────────┴─────────────┘
```

### Parties prenantes

| Acteur | Rôle | Nombre estimé |
|--------|------|---------------|
| Ministère de l'Agriculture | Direction stratégique, données agricoles | 500 |
| Ministère de l'Environnement | Surveillance écologique, risques naturels | 300 |
| Ministère des Ressources Hydrauliques | Gestion de l'eau, barrages, aquifères | 400 |
| Ministère de la Défense | Cartographie stratégique, sécurité territoriale | 200 |
| Protection Civile | Alertes catastrophes, gestion de crise | 150 |
| Autorités Régionales (24) | Administration territoriale | 1 200 |
| Municipalités (350+) | Gestion locale, permis, urbanisme | 3 500 |
| Centres de Recherche (15) | Analyse scientifique, modélisation | 300 |
| Agriculteurs et coopératives | Exploitation, données terrain | 10 000+ |
| **Total utilisateurs** | | **~16 650** |

---

## 3.2 Fonctionnalités Stratégiques

### 3.2.1 Cartographie nationale des cultures

- Identification automatique des cultures par satellite (Sentinel-2, 10m)
- Classification supervisée avec réseau de neurones (SegFormer)
- Mise à jour hebdomadaire pendant la saison agricole
- Historique sur 10 ans (2017-2027)
- Export au format Shapefile, GeoJSON, GeoPackage

### 3.2.2 Détection des maladies

- Analyse spectrale multi-temporelle
- Détection précoce du stress hydrique et nutritionnel
- Identification des foyers épidémiques (rouille, mildiou, fusariose)
- Alertes automatisées dans un rayon de 10 km autour des foyers
- Recommandations de traitement différenciées par parcelle

### 3.2.3 Détection du stress hydrique

- Indice NDWI calculé en continu
- Comparaison avec les normales saisonnières
- Estimation des besoins en irrigation par culture
- Couplage avec les données des stations météo IoT
- Bulletin hebdomadaire de stress hydrique national

### 3.2.4 Prévision des rendements

- Modèle hybride CNN + Random Forest
- Entraînement sur 10 ans de données historiques
- Précision cible : ±5% à l'échelle nationale, ±15% à l'échelle parcellaire
- Publication mensuelle des prévisions
- API accessible aux centres de recherche

### 3.2.5 Surveillance des sécheresses

- Indice SPEI (Standardized Precipitation-Evapotranspiration Index)
- Indice VCI (Vegetation Condition Index)
- Cartographie du risque à 1 mois, 3 mois, 6 mois
- Seuils d'alerte paramétrables par région
- Bulletin décadaire de sécheresse

### 3.2.6 Surveillance des incendies

- Détection temps réel via Sentinel-3 (thermique) et MODIS
- Modèle de propagation du feu (Rothermel)
- Cartographie des zones brûlées (NBR)
- Estimation des émissions de carbone
- Alerte proactive basée sur les conditions météo (indice Haines)

---

## 3.3 Surveillance Géologique

### 3.3.1 Cartographie géologique nationale

- Carte géologique vectorielle au 1:50 000
- Modèle numérique de terrain (MNT) 5m
- Lithologie, stratigraphie, structures tectoniques
- Base de données des sondages et forages
- API WMS/WFS standard OGC

### 3.3.2 Analyse des bassins sédimentaires

- Modélisation 3D des bassins
- Cartographie des formations aquifères
- Analyse des séquences sédimentaires
- Identification des zones de recharge

### 3.3.3 Cartographie structurale

- Failles actives et inactives
- Plis, diaclases, linéaments
- Analyse de la déformation (stéréonet)
- Coupes géologiques automatisées

### 3.3.4 Surveillance des glissements de terrain

- InSAR (Interferometric Synthetic Aperture Radar) via Sentinel-1
- Déplacement millimétrique détectable
- Cartographie de susceptibilité (facteurs : pente, lithologie, pluviométrie)
- Seuils d'alerte paramétrables
- Zones à risque classées de 1 à 5

### 3.3.5 Détection des zones à risque

- Multi-aléas : sismique, glissement, inondation, effondrement
- Croisement avec les enjeux (population, infrastructures)
- Cartographie réglementaire (PPR) automatisée
- Mise à jour annuelle

---

## 3.4 Gestion de l'Eau

### 3.4.1 Cartographie des aquifères

- Modélisation 3D des systèmes aquifères
- Piézométrie temps réel
- Qualité physico-chimique (pH, CE, TDS, nitrates, chlorures)
- Vulnérabilité DRASTIC
- Volumes exploitables par nappe

### 3.4.2 Suivi des nappes phréatiques

- Réseau de 500+ piézomètres automatiques
- Transmission IoT (LoRaWAN / 4G)
- Graphiques d'évolution (journalier, mensuel, annuel)
- Seuils d'alerte (baisse rapide, niveau critique)
- Bulletin mensuel de situation hydrologique

### 3.4.3 Surveillance des barrages

- Intégration des données des 50+ barrages nationaux
- Niveau de retenue, débit entrant/sortant
- Analyse structurale (déformation, fuites)
- Modèle hydrologique de bassin versant
- Plan de gestion des crues

### 3.4.4 Gestion des ressources hydriques

- Bilan hydrique national (pluie, évapotranspiration, ruissellement, infiltration)
- Allocation par usage (agricole, industriel, domestique)
- Prévision saisonnière des apports
- Scénarios de changement climatique
- Plan de sécheresse automatisé

---

## 3.5 Intelligence Spatiale

### 3.5.1 Intégration satellitaire

| Satellite | Résolution | Bande spectrale | Fréquence | Usage |
|-----------|-----------|-----------------|-----------|-------|
| Sentinel-1 (C-SAR) | 10-40m | Bande C (5.405 GHz) | 6 jours | InSAR, humidité sol |
| Sentinel-2 (MSI) | 10-60m | 13 bandes (VNIR-SWIR) | 5 jours | NDVI, NDWI, classification |
| Landsat 8 (OLI) | 15-100m | 11 bandes | 16 jours | Séries temporelles |
| Landsat 9 (OLI-2) | 15-100m | 11 bandes | 16 jours | Continuité Landsat |
| MODIS (Terra/Aqua) | 250-1000m | 36 bandes | 1-2 jours | Brûlages, SST, incendies |
| Copernicus (ensemble) | Multi | Multi | 1-6 jours | Données européennes |

### 3.5.2 Traitement automatique des indices

| Indice | Formule | Usage | Satellite |
|--------|---------|-------|-----------|
| NDVI | (NIR - RED) / (NIR + RED) | Végétation | Sentinel-2, Landsat 8/9 |
| NDWI | (NIR - SWIR) / (NIR + SWIR) | Eau / stress hydrique | Sentinel-2 |
| SAVI | ((NIR - RED) / (NIR + RED + L)) × (1+L) | Végétation ajustée sol | Sentinel-2 |
| EVI | 2.5 × (NIR - RED) / (NIR + 6×RED - 7.5×BLUE + 1) | Végétation améliorée | MODIS, Sentinel-2 |
| NBR | (NIR - SWIR2) / (NIR + SWIR2) | Brûlages | Landsat 8/9 |
| MNDWI | (GREEN - SWIR) / (GREEN + SWIR) | Eau modifié | Sentinel-2 |
| NDGI | (GREEN - RED) / (GREEN + RED) | Stade phénologique | Sentinel-2 |
| CIRE | (NIR / REDEDGE) - 1 | Chlorophylle | Sentinel-2 |
| PSRI | (RED - GREEN) / (REDEDGE) | Stress végétation | Sentinel-2 |
| NDII | (NIR - SWIR1) / (NIR + SWIR1) | Contenu en eau | Landsat 8/9 |

### 3.5.3 Détection des changements

- Algorithme CCDC (Continuous Change Detection and Classification)
- Détection des changements de culture, déforestation, urbanisation
- Analyse multi-temporelle à pas de temps décadaire
- Matrice de transition annuelle
- Alertes automatisées pour les changements non déclarés

---

## 3.6 Intelligence Artificielle

### 3.6.1 Computer Vision

| Modèle | Usage | Framework | Précision cible |
|--------|-------|-----------|-----------------|
| **YOLOv12** | Détection des cultures, maladies, infrastructures | PyTorch | mAP > 85% |
| **SegFormer** | Segmentation sémantique des parcelles et cultures | PyTorch | mIoU > 80% |
| **EfficientNet** | Classification des maladies foliaires | TensorFlow | Accuracy > 92% |
| **U-Net++** | Segmentation des plans d'eau, zones brûlées | PyTorch | Dice > 0.85 |
| **Mask R-CNN** | Détection des bâtiments, serres, bassins | Detectron2 | AP > 70% |
| **ViT (Vision Transformer)** | Analyse multi-temporelle des changements | PyTorch | F1 > 0.80 |

### 3.6.2 Deep Learning

**Architecture CNN pour la classification des cultures :**

```
Input (224×224×13 bands Sentinel-2)
    │
    ├── Conv3D(13→64, kernel=3×3×3)
    │             ↓
    ├── ResNet50 Backbone (pretrained on ImageNet, fine-tuned)
    │             ↓
    ├── Feature Pyramid Network (FPN)
    │             ↓
    └── Classification Head → 15 classes de cultures
```

**Architecture Vision Transformer pour la détection des changements :**

```
Input (sequence of 6 dates, 224×224×13)
    │
    ├── Patch Embedding (16×16 patches)
    │             ↓
    ├── Positional Encoding (temporal + spatial)
    │             ↓
    ├── 12× Transformer Encoder (multi-head attention, 8 heads)
    │             ↓
    └── Change Detection Head → Binary change mask
```

### 3.6.3 Analyse prédictive

**Prévision des rendements :**

```
Inputs : NDVI timeseries, météo, sol, pratiques culturales
         ↓
    LSTM (sequence-to-sequence, 128 hidden)
         ↓
    Attention Layer
         ↓
    Dense(64) → ReLU → Dropout(0.2) → Dense(1)
         ↓
    Prédiction : rendement (t/ha) ± intervalle de confiance
```

**Prévision des sécheresses :**

```
Inputs : SPEI, VCI, SST, NAO, ENSO, précipitations prévues (GCM)
         ↓
    XGBoost (500 trees, max_depth=8)
         ↓
    Prophet (seasonal decomposition)
         ↓
    Ensemble weighting (60% XGBoost / 40% Prophet)
         ↓
    Prédiction : probabilité de sécheresse à 1/3/6 mois
```

**Prévision des catastrophes naturelles :**

| Catastrophe | Modèle | Horizon | Entraînement |
|-------------|--------|---------|-------------|
| Incendie | Random Forest + Rothermel | 72h | 15 ans historique |
| Inondation | LSTM + HEC-RAS | 48h | 20 ans + simulations |
| Glissement | XGBoost + InSAR | 7 jours | 10 ans |
| Séisme | Poisson ETAS | — | Catalogue 50 ans |

---

## 3.7 Système de Surveillance Avancée

### 3.7.1 Drones autonomes

- Flotte de 50 drones (DJI Matrice 350, senseFly eBee X)
- Caméras multispectrales (RedEdge-P, 5 bandes)
- Caméras thermiques (FLIR Duo Pro R)
- LiDAR (DJI Zenmuse L2)
- Logiciel de mission : QGroundControl
- Vols automatiques programmés ou déclenchés par événement
- Base de données des missions : DroneLogbook

### 3.7.2 Stations météo IoT

- 500 stations (Davis Vantage Pro2, Campbell Scientific)
- Mesures : température, humidité, précipitation, vent, rayonnement solaire
- Transmission : LoRaWAN (primaire), 4G (secondaire)
- Fréquence : 15 minutes en routine, 5 minutes en alerte
- Alimentation : panneau solaire + batterie LiFePO4

### 3.7.3 Capteurs hydrologiques

| Capteur | Mesure | Technologie | Précision |
|---------|--------|-------------|-----------|
| Piézomètre automatique (x500) | Niveau d'eau | Pression, radar | ±1 cm |
| Capteur de qualité (x200) | pH, CE, TDS, turbidité | Électrochimique | ±2% |
| Débitmètre (x100) | Débit cours d'eau | Doppler, radar | ±5% |
| Pluviomètre (x300) | Précipitation | Auget basculeur | ±2% |
| Capteur humidité sol (x2000) | Humidité volumétrique | TDR, FDR | ±3% |

### 3.7.4 Capteurs géotechniques

- Inclinomètres (x100) — glissements de terrain
- Extensomètres (x50) — failles actives
- Accéléromètres (x30) — surveillance sismique
- Piézomètres profonds (x200) — aquifères captifs
- Stations GNSS (x100) — déformation crustale (mm/an)

### 3.7.5 Caméras intelligentes

- 200 caméras fixes (Hikvision, Axis)
- Vision par ordinateur embarquée (NVIDIA Jetson Orin)
- Détection : fumée, feu, crues, intrusions
- Transmission : fibre (villes), 4G/5G (zones rurales)
- Stockage local 7 jours, cloud 30 jours

---

## 3.8 Centre National de Commandement

### 3.8.1 Infrastructure physique

- **Salle de commandement principale** — 200 m², écran vidéo 12×3 m, 50 postes
- **Salle de crise** — 80 m², 20 postes, isolation acoustique
- **Salle de backup** — site distant, 100 m², réplique temps réel
- **Datacenter** — Tier III, 500 m², PUE <1.4

### 3.8.2 Carte nationale temps réel

- Fond de carte : Orthophoto 25 cm, MNT 5m
- Couches vectorielles tuilées (vector tiles) pour fluidité
- Rafraîchissement automatique toutes les 30 secondes
- Filtres par : région, alerte, type de culture, risque
- Légende interactive, mesure de distance/surface
- Export PDF A0 des cartes

### 3.8.3 Tableau de bord stratégique

| Widget | Données | Rafraîchissement |
|--------|---------|------------------|
| Surface agricole totale par région | ha, évolution | Journalier |
| Rendement prévisionnel par culture | t/ha, tendance | Hebdomadaire |
| Stress hydrique national | % parcelles affectées | Quotidien |
| Alertes actives | Nombre, type, sévérité | Temps réel |
| Foyers de maladie | Nombre, localisation | Hebdomadaire |
| Zones brûlées (année en cours) | ha, comparaison | Mensuel |
| Niveau moyen des nappes | m, tendance | Mensuel |
| Production estimée par culture | tonnes, valeur | Mensuel |

### 3.8.4 Alertes automatiques

**Système de notification multi-niveaux :**

| Niveau | Délai | Canal | Destinataires | Exemple |
|--------|-------|-------|---------------|---------|
| **Information** | Bulletin | Email, Dashboard | Tous | Prévisions saisonnières |
| **Surveillance** | 24h | Email + SMS | Régionaux | Stress hydrique modéré |
| **Alerte** | 6h | SMS + Appel | Préfets | Risque incendie élevé |
| **Critique** | Immédiat | Tous canaux + sirène | Ministère + PC | Inondation majeure |
| **Catastrophe** | Immédiat | Chaîne nationale | Tous état | Séisme > 6.0 |

### 3.8.5 Rapports automatisés

| Rapport | Périodicité | Format | Destinataires |
|---------|-------------|--------|---------------|
| Bulletin agricole hebdomadaire | Hebdomadaire | PDF, HTML | Ministère, régions |
| Situation hydrologique mensuelle | Mensuel | PDF, XLSX | Ressources Hydrauliques |
| Risques naturels trimestriel | Trimestriel | PDF | Protection Civile |
| Rapport annuel de performance | Annuel | PDF, Présentation | Gouvernement |
| Rapport de crise | À l'événement | PDF, Temps réel | Cellule de crise |

### 3.8.6 Gestion de crise

- Mode "crise" activable par le commandement
- Dashboard dédié avec carte de situation
- Chronologie des événements horodatée
- Gestion des ressources (hélicoptères, pompiers, véhicules)
- Messagerie sécurisée entre acteurs de crise
- Journal de bord numérique
- Bilan post-crise automatisé

---

## 3.9 Cybersécurité Gouvernementale

### 3.9.1 Conformité et normes

| Norme | Domaine | Niveau requis | Statut cible |
|-------|---------|---------------|--------------|
| **ISO 27001:2022** | SMSI | Annexe A | Certification année 2 |
| **NIST CSF 2.0** | Cybersécurité | Profile Target (Tier 3) | Year 1 |
| **Zero Trust Architecture** | NIST SP 800-207 | Full deployment | Year 2 |
| **RGPD / Loi nationale** | Données personnelles | DPIA annuel | Year 1 |

### 3.9.2 Architecture Zero Trust

```
┌──────────────────────────────────────────────────────────────────┐
│                     ZERO TRUST ARCHITECTURE                        │
│                                                                    │
│  ┌──────┐   ┌──────────┐   ┌────────┐   ┌──────────────────────┐ │
│  │ User │──▶│ PEP/PA    │──▶│ Policy │──▶│     Infrastructure  │ │
│  │      │   │ Gateway   │   │ Engine │   │    ┌──────────┐     │ │
│  └──────┘   └──────────┘   └────────┘   │    │ Micro-    │     │ │
│       │             │              │      │    │ services │     │ │
│       ▼             ▼              ▼      │    ├──────────┤     │ │
│  ┌──────────┐  ┌──────────┐  ┌────────┐  │    │ Data     │     │ │
│  │ MFA      │  │ Device   │  │ Session │  │    │ Stores   │     │ │
│  │ (TOTP)   │  │ Posture  │  │ Manager │  │    └──────────┘     │ │
│  └──────────┘  └──────────┘  └────────┘  └──────────────────────┘ │
└──────────────────────────────────────────────────────────────────┘

Composants :
- PEP (Policy Enforcement Point) : API Gateway (Kong / APISIX)
- PDP (Policy Decision Point) : OPA (Open Policy Agent)
- IAM : Keycloak / FreeIPA
- MFA : TOTP + FIDO2/WebAuthn (hardware keys)
- Device Posture : FleetDM + osquery
- Session Management : Redis Cluster + JWT refresh rotation
```

### 3.9.3 Contrôles de sécurité techniques

| Contrôle | Technologie | Implémentation |
|----------|-------------|----------------|
| **WAF** | ModSecurity / Coraza | Reverse proxy niveau 7 |
| **API Gateway** | Kong / APISIX | Rate limiting, auth, logging |
| **SIEM** | Wazuh / Elastic Security | Collecte logs, corrélation |
| **SOC** | 24/7 - équipe L1/L2/L3 | Surveillance, réponse incidents |
| **EDR** | Wazuh / Velociraptor | Endpoints serveurs |
| **Vulnerability Scanner** | OpenVAS / Nessus | Mensuel |
| **SAST** | Semgrep / SonarQube | CI/CD pipeline |
| **DAST** | OWASP ZAP | Semaine pré-déploiement |
| **Secrets Manager** | Vault (HashiCorp) | Rotation automatique |
| **PKI** | EJBCA / cert-manager (K8s) | Certificats TLS automatisés |

### 3.9.4 Chiffrement

| Couche | Algorithme | Usage |
|--------|------------|-------|
| **Transport (TLS)** | TLS 1.3, X25519, AES-256-GCM | Toutes les communications externes |
| **mTLS** | TLS 1.3 + certificats mutuels | Communications inter-services |
| **Données au repos** | AES-256-XTS | Volumes de stockage |
| **Base de données** | pgcrypto (AES-256) + TDE | Colonnes sensibles |
| **Backup** | AES-256-GCM | Tous les backups |
| **Clés** | HSM (Hardware Security Module) | Stockage des clés maîtresses |
| **JWT** | RS256 (RSA 4096-bit) | Tokens d'authentification |

### 3.9.5 Détection des menaces

| Menace | Méthode de détection | Temps de réponse |
|--------|---------------------|-----------------|
| **Intrusion réseau** | IDS/IPS (Suricata) + NTA | < 5 minutes |
| **DDoS** | Cloudflare / Rate limiting + Auto-scaling | < 1 minute |
| **Malware** | EDR (Wazuh) + YARA + ClamAV | < 15 minutes |
| **Ransomware** | Honeypots + FIM (File Integrity Monitoring) | < 5 minutes |
| **Accès non autorisé** | IAM Alerts + UEBA (User and Entity Behavior Analytics) | < 1 minute |
| **Exfiltration de données** | DLP (Data Loss Prevention) + NTA | Temps réel |
| **Attaque chaîne d'approvisionnement** | SBOM (Software Bill of Materials) + Grype/Trivy | CI/CD |

### 3.9.6 Plans de réponse aux incidents

| Phase | Durée | Actions |
|-------|-------|---------|
| 1. Préparation | Continue | Documents, équipes, outils |
| 2. Identification | < 30 min | SIEM alerts, qualification |
| 3. Confinement | < 2h | Isolation réseau, snapshot forensique |
| 4. Éradication | < 8h | Nettoyage, patching, rotation credentials |
| 5. Rétablissement | < 24h | Restauration, tests |
| 6. Retour d'expérience | < 72h | Post-mortem, mesures correctives |

---

## 3.10 Architecture Technique Cible

### 3.10.1 Stack technologique

| Couche | Technologie | Justification |
|--------|-------------|---------------|
| **Frontend Web** | Next.js 15 + React 19 + TypeScript 6 | SSR, SEO, performances |
| **Design System** | TailwindCSS 4 + Radix UI + shadcn/ui | Accessibilité, vitesse |
| **State Management** | Zustand 5 + TanStack Query 5 | Stores métier + cache serveur |
| **Cartographie Web** | Leaflet + MapLibre GL JS + OpenLayers | Rendu vectoriel, tuiles |
| **Graphiques** | D3.js 7 + Recharts + deck.gl | Performance grandes données |
| **Backend API** | FastAPI (Python 3.12) | Performance, typage, docs auto |
| **API GraphQL** | Strawberry GraphQL (Python) | Flexibilité requêtes |
| **Base de données** | PostgreSQL 16 + PostGIS 3.5 + TimescaleDB | Spatial, temporel |
| **Cache** | Redis 7 Cluster | Session, cache, rate limiting |
| **Message Broker** | Apache Kafka 4 + Schema Registry | Streaming événements |
| **IA / ML** | PyTorch 3 + TensorFlow 3 + Triton Inference Server | Inférence GPU |
| **Traitement satellite** | GDAL 3.10 + Rasterio + xarray + STAC | Rasters, clouds optimisés |
| **Serverless** | Knative / OpenFaaS | Traitements à la demande |
| **Orchestration** | Kubernetes (K3s / RKE2) | Conteneurisation edge |
| **CI/CD** | GitLab CI / ArgoCD | GitOps, déploiement continu |
| **Monitoring** | Prometheus + Grafana + Loki + Tempo | Métriques, logs, traces |
| **Logging** | OpenTelemetry + Elasticsearch | Traçabilité complète |

### 3.10.2 Architecture détaillée

```
┌─────────────────────────────────────────────────────────────────────┐
│                        USERS (Web/Mobile/API)                         │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────────┐
│                     CDN (Cloudflare / Akamai)                         │
│            DDoS protection, WAF, SSL termination, caching             │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────────┐
│                    API GATEWAY (Kong / APISIX)                        │
│    Auth, Rate Limiting, Routing, Transformation, Logging, mTLS        │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
           ┌───────────────┼───────────────────┐
           │               │                   │
┌──────────▼──────────┐ ┌──▼────────────────┐ ┌▼──────────────────────┐
│   FRONTEND (Next.js)│ │  REST API (FastAPI)│ │  GRAPHQL (Strawberry) │
│   • SSR / ISR       │ │  • /api/v1/*      │ │  • /graphql           │
│   • WebSocket       │ │  • SSE events     │ │  • Subscriptions      │
│   • PWA / Offline   │ │  • OpenAPI docs   │ │  • Federation         │
└─────────────────────┘ └────────┬──────────┘ └───────────────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │     AUTH SERVICE         │
                    │  Keycloak / OIDC / MFA   │
                    │  LDAP / SAML / PKI       │
                    └─────────────────────────┘
                                 │
           ┌─────────────────────┼────────────────────────────┐
           │                     │                            │
┌──────────▼──────────┐ ┌───────▼────────┐  ┌───────────────▼────────┐
│   MICROSERVICES      │ │  MESSAGE BUS  │  │       DATA LAYER       │
│                      │ │  (Kafka)      │  │                        │
│ • parcelle-service   │ │               │  │ • PostgreSQL+PostGIS   │
│ • culture-service    │ │ • events      │  │ • TimescaleDB (series) │
│ • forage-service     │ │ • commands    │  │ • Redis (cache)        │
│ • satellite-service  │ │ • streams     │  │ • MinIO (S3 objects)   │
│ • ia-service         │ │ • schemas     │  │ • Elasticsearch (logs) │
│ • alerte-service     │ │               │  │ • Neo4j (graphe)       │
│ • rapport-service    │ │               │  │                        │
│ • sync-service       │ │               │  │                        │
│ • drone-service      │ │               │  │                        │
│ • iot-service        │ │               │  │                        │
└──────────────────────┘ └───────────────┘  └────────────────────────┘
                                                      │
                          ┌───────────────────────────┴──────────────┐
                          │                   BACKEND NEW             │
                          │   backend_new/app/ (FastAPI)              │
                          │   backend_new/sql/schema.sql (PostGIS)     │
                          │   docker-compose.yml (services)           │
                          └──────────────────────────────────────────┘
```

### 3.10.3 Flux de données (Data Pipeline)

```
Sources ──▶ Ingestion ──▶ Transformation ──▶ Storage ──▶ Exposition
  │              │               │               │             │
  ▼              ▼               ▼               ▼             ▼
Satellites   STAC API        GDAL / Rasterio   S3 (COG)      WMS/WMTS
IoT           MQTT/Kafka     Spark/Flink       TimescaleDB   REST/GraphQL
Drones        REST + FTP     Python ETL        PostGIS       WebSocket
Terrain       REST / Mobile  Validation        JSONB         CSV/GeoJSON
APIs externes REST           Normalisation     Cache Redis   OGC API
```

---

## 3.11 Architecture Microservices

### 3.11.1 Diagramme des services

```
┌───────────────────────────────────────────────────────────────────────────┐
│                         SERVICE MAP - NAIP                                  │
│                                                                             │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌──────────────────────┐ │
│  │ Auth       │  │ Parcelle   │  │ Culture    │  │ Forage               │ │
│  │ Service    │  │ Service    │  │ Service    │  │ Service              │ │
│  ├────────────┤  ├────────────┤  ├────────────┤  ├──────────────────────┤ │
│  │ Register   │  │ CRUD       │  │ Catalog    │  │ CRUD                 │ │
│  │ Login      │  │ Geom       │  │ Planting   │  │ Géolocalisation      │ │
│  │ MFA        │  │ Analyse    │  │ Planning   │  │ Piézométrie          │ │
│  │ Refresh    │  │ Proprio    │  │ Rotation   │  │ Débit                │ │
│  │ LDAP       │  │ Historique │  │ Maladies   │  │ Historique           │ │
│  └─────┬──────┘  └─────┬──────┘  └─────┬──────┘  └──────────┬───────────┘ │
│        │               │                │                    │             │
│  ┌─────▼───────────────▼────────────────▼────────────────────▼───────────┐│
│  │                         API GATEWAY (Kong)                            ││
│  └─────┬───────────────┬────────────────┬────────────────────┬───────────┘│
│        │               │                │                    │             │
│  ┌─────▼──────┐  ┌─────▼──────┐  ┌─────▼──────┐  ┌─────────▼──────────┐ │
│  │ Satellite  │  │ IA         │  │ Alerte     │  │ Rapport            │ │
│  │ Service    │  │ Service    │  │ Service    │  │ Service            │ │
│  ├────────────┤  ├────────────┤  ├────────────┤  ├────────────────────┤ │
│  │ Ingestion  │  │ Prédiction │  │ Règles     │  │ Génération         │ │
│  │ Indices    │  │ Vision     │  │ Notification│  │ Templates          │ │
│  │ NDVI/NDWI  │  │ DeepLearn  │  │ Escalade   │  │ Historique         │ │
│  │ Changement │  │ LLM        │  │ SIEM       │  │ Export PDF/XLSX    │ │
│  │ Archives   │  │ Reco.      │  │            │  │                    │ │
│  └────────────┘  └────────────┘  └────────────┘  └────────────────────┘ │
│                                                                          │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────────────┐ │
│  │ Sync       │  │ Drone      │  │ IoT         │  │ Data               │ │
│  │ Service    │  │ Service    │  │ Service     │  │ Service            │ │
│  ├────────────┤  ├────────────┤  ├────────────┤  ├────────────────────┤ │
│  │ Offline    │  │ Missions   │  │ Sensor      │  │ Import CSV/GeoJSON │ │
│  │ Conflict   │  │ Télémetry  │  │ TimeSeries  │  │ Export             │ │
│  │ Merge      │  │ Imagerie   │  │ Alerting    │  │ Transformation     │ │
│  │ WebSocket  │  │ Trajectoire│  │ Gateway     │  │ API OGC            │ │
│  └────────────┘  └────────────┘  └────────────┘  └────────────────────┘ │
└───────────────────────────────────────────────────────────────────────────┘
```

### 3.11.2 Flux de données inter-services

```
1. INGESTION SATELLITE ──▶ Satellite Service ──▶ Kafka ──▶ IA Service
                           └──────────────────────▶ Data Service ──▶ S3
                           └──────────────────────▶ Alerte Service

2. DÉTECTION MALADIE ──▶ IA Service ──▶ Kafka ──▶ Culture Service
                                             └──▶ Alerte Service
                                             └──▶ Notification (email/SMS)

3. MISE À JOUR TERRAIN ──▶ Sync Service ──▶ Parcelle Service ──▶ Kafka
   (agent mobile)                    ◀────── WebSocket push ──────┘

4. CRISE CATASTROPHE ──▶ Alerte Service ──▶ Notification (tous canaux)
                        └────────────────▶ Rapport Service
                        └────────────────▶ Dashboard (temps réel WebSocket)
```

### 3.11.3 Diagramme réseau

```
┌──────────────────┐       ┌─────────────────────┐       ┌─────────────────┐
│   PUBLIC         │       │   DMZ                │       │   PRIVATE       │
│                  │       │                      │       │                 │
│  Users (Web) ────┼──────▶│  Load Balancer ──────┼──────▶│  API Gateway    │
│  Mobile Apps ────┼──────▶│  (HAProxy/Nginx)     │       │  (Kong)         │
│  API Clients ────┼──────▶│                      │       │                 │
│                  │       │  WAF (ModSecurity)    │       │  Auth Service   │
│                  │       │                      │       │                 │
│                  │       │  CDN (Cloudflare)    │       │  Frontend SSR   │
│                  │       │                      │       │  (Next.js)      │
└──────────────────┘       └──────────────────────┘       └─────────────────┘
                                                                    │
┌────────────────────────────────────────────────────────────────────┴──────┐
│                         SERVICE NETWORK (Kubernetes)                       │
│                                                                             │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌──────────────────────┐ │
│  │ Micro-     │  │ Micro-     │  │ Micro-     │  │   Commun             │ │
│  │ services   │◀─┤ services   │◀─┤ services   │◀─┤   Bus                │ │
│  │ (HTTP)     │  │ (HTTP)     │  │ (HTTP)     │  │   Kafka + ZooKeeper  │ │
│  └────────────┘  └────────────┘  └────────────┘  └──────────────────────┘ │
│                                                                             │
│  ┌────────────────────┐  ┌────────────────────┐  ┌──────────────────────┐ │
│  │   Cache Layer      │  │   Data Layer       │  │   Inference          │ │
│  │   Redis Cluster    │  │   PostgreSQL/PostGIS│  │   Triton + GPU       │ │
│  │   3 masters +      │  │   TimescaleDB       │  │   NVIDIA A100/H100  │ │
│  │   3 replicas       │  │   MinIO (S3)        │  │   PyTorch + TF      │ │
│  └────────────────────┘  └────────────────────┘  └──────────────────────┘ │
│                                                                             │
│  ┌────────────────────┐  ┌────────────────────┐  ┌──────────────────────┐ │
│  │   Monitoring       │  │   Logging          │  │   Security           │ │
│  │   Prometheus       │  │   ELK Stack        │  │   Vault + OPA        │ │
│  │   Grafana          │  │   OpenTelemetry    │  │   Falco + Trivy      │ │
│  │   AlertManager     │  │   Loki             │  │   Keycloak           │ │
│  └────────────────────┘  └────────────────────┘  └──────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
┌───────────────────────────────────┴────────────────────────────────────────┐
│                           STORAGE NETWORK                                   │
│                                                                             │
│  ┌────────────────────┐  ┌────────────────────┐  ┌──────────────────────┐ │
│  │   NAS Primaire     │  │   NAS Secondaire   │  │   Glacier / Backup   │ │
│  │   (datacenter A)   │  │   (datacenter B)   │  │   (région distante)  │ │
│  │   100 TB NVMe      │  │   100 TB HDD       │  │   500 TB froid       │ │
│  │   Sync temps réel  │  │   Async 15 min     │  │   Backup journalier  │ │
│  └────────────────────┘  └────────────────────┘  └──────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 3.12 Tableau de bord national par rôle

### 3.12.1 Ministre

```
┌─────────────────────────────────────────────────────────────────────────┐
│  TABLEAU DE BORD MINISTRE — Vue Synthèse Nationale                      │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  [KPIs]  Surface agricole  │  Rendement moyen │  Production totale     │
│          12.4 M ha         │  4.2 t/ha        │  52.1 M tonnes         │
│          ▲ +2.3% vs 2025   │  ▼ -5.1% vs 2025 │  ▬ -1.2% vs 2025      │
│                                                                         │
│  [CARTE NATIONALE]          ┌─────────────────────────────────────┐    │
│                             │   Carte de France avec couches :   │    │
│                             │   • Cultures par département       │    │
│                             │   • Alertes actives (points chauds) │    │
│                             │   • Zones à risque                 │    │
│                             └─────────────────────────────────────┘    │
│                                                                         │
│  [ALERTES RÉCENTES]  2 critiques  │  5 élevées  │  12 moyennes        │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │ Incendie Gard — 120 ha brûlés — 15/06 14h30                     │  │
│  │ Sécheresse PACA — alerte niveau 3 — 14/06                       │  │
│  │ Inondation Var — 3 communes — 13/06                             │  │
│  │ Maladie blé — foyer détecté Eure-et-Loir — 12/06               │  │
│  └──────────────────────────────────────────────────────────────────┘  │
│                                                                         │
│  [RAPPORTS]  Bulletin hebdo │ Situation hydrologique │ Incendies juin │
│                                                                         │
│  [GRAPHES]  Évolution production │ Budget alloué │ Efficacité mesures │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.12.2 Gouverneur / Délégué régional

```
┌─────────────────────────────────────────────────────────────────────────┐
│  TABLEAU DE BORD RÉGIONAL — Région Provence-Alpes-Côte d'Azur          │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  Surface agricole régionale : 285 000 ha  │  Rendement : 3.8 t/ha      │
│  Nombre d'exploitations : 12 450          │  Alerte sécheresse : NIV 3 │
│                                                                         │
│  [CARTE RÉGIONALE]   Couches actives : cultures, forages, alertes      │
│                                                                         │
│  [PAR DÉPARTEMENT]   │  Alpes-Maritimes  │  Var  │  Bouches-du-Rhône  │
│  ┌───────────────────┼───────────────────┼───────┼────────────────────┐ │
│  │ Maïs : 2,500 ha   │  800 ha          │ 1,200│  500               │ │
│  │ Blé : 8,200 ha    │  950 ha          │ 3,500│  3,750             │ │
│  │ Vigne : 15,000 ha │  2,000 ha        │ 6,000│  7,000             │ │
│  └───────────────────┴───────────────────┴───────┴────────────────────┘ │
│                                                                         │
│  [RESSOURCES]  Forages : 342  │  Barrages : 8  │ Stations météo : 45  │
│                                                                         │
│  [POMPIERS]  Incendies 2026 : 37  │  Surface brûlée : 420 ha           │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.12.3 Agriculteur

```
┌─────────────────────────────────────────────────────────────────────────┐
│  TABLEAU DE BORD AGRICULTEUR — Parcelle A1 - Exploitation Dupont      │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  [MA PARCELLE]  Surface : 12.5 ha  │  Culture : Blé tendre            │
│  Sol : Argilo-calcaire  │  Irrigation : Goutte-à-goutte                │
│                                                                         │
│  [SANTÉ]  NDVI : 0.72 (▲ bon)  │  Stress hydrique : Faible           │
│  Maladies : Aucune détectée     │  Prochaine fertilisation : J+12     │
│                                                                         │
│  [PRÉVISIONS]  Rendement estimé : 5.2 t/ha (±0.4)                     │
│  Date récolte estimée : 15 juillet (±5 jours)                          │
│  Prix prévisionnel : 185 €/t                                            │
│                                                                         │
│  [RECOMMANDATIONS IA]  Fertilisation N : 30 kg/ha à J+3                │
│  Irrigation : 25 mm dans 5 jours (précipitations insuffisantes)        │
│  Traitement fongicide : Non nécessaire                                 │
│                                                                         │
│  [ACTIONS]  Déclarer récolte │ Signalement maladie │ Demander aide    │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.12.4 Géologue

```
┌─────────────────────────────────────────────────────────────────────────┐
│  TABLEAU DE BORD GÉOLOGUE — Secteur Sud-Est                            │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  [CARTE GÉOLOGIQUE]  Échelle : 1:50 000 │ Légende : lithostratigraphie│
│                                                                         │
│  [FAILLES ACTIVES]  5 dans le secteur  │  Dernière activité : 2024    │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ Faille de la Durance   — active   — 3 mm/an   — risque 4/5     │   │
│  │ Faille de Nîmes        — active   — 1 mm/an   — risque 3/5     │   │
│  │ Faille de la Moyenne   — inactive — 0 mm/an   — risque 1/5     │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                         │
│  [INSAR]  Déplacement : -2 mm (subsidence)  │  Précision : ±1 mm     │
│  Glissement de terrain : 3 sites surveillés │ Stabilité : OK         │
│                                                                         │
│  [RESSOURCES]  Forages profonds : 128  │  Aquifères : 12             │
│  Sondages disponibles : 2,450  │  Dernière mise à jour : 01/06/2026   │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 3.12.5 Analyste SIG / Chercheur

```
┌─────────────────────────────────────────────────────────────────────────┐
│  TABLEAU DE BORD ANALYSTE — Outils SIG                                 │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  [COUCHES DISPONIBLES]                                                   │
│  ☑ Cultures 2026 (Sentinel-2, 10m)    │  ☑ MNT 5m IGN                 │
│  ☑ NDVI mensuel 2024-2026             │  ☑ Carte géologique 1/50k    │
│  ☑ Forages et aquifères               │  ☑ Parcelles cadastrales     │
│  ☑ Alertes historiques                │  ☑ Infrastructures routières │
│                                                                         │
│  [WMS/WFS]  Service WMS : /geoserver/wms  │  WFS : /geoserver/wfs     │
│  STAC API : /stac/search  │  OGC API Features : /collections          │
│                                                                         │
│  [TÉLÉCHARGEMENT]  Shapefile │ GeoJSON │ GeoPackage │ CSV │ GeoTIFF  │
│                                                                         │
│  [EXPORT]  Carte A0 PDF │ Rapport personnalisé │ Données brutes       │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

# 4. Livrables

## 4.1 Cahier des Charges SRS (Software Requirements Specification)

Le SRS complet est un document de 300+ pages. Voici la table des matières et
les sections principales :

```
1. Introduction
   1.1 Objectif
   1.2 Contexte
   1.3 Définitions, acronymes, abréviations
   1.4 Références
   1.5 Vue d'ensemble du document

2. Description générale
   2.1 Perspective du produit
   2.2 Fonctions du produit
   2.3 Caractéristiques des utilisateurs
   2.4 Contraintes générales
   2.5 Hypothèses et dépendances

3. Exigences fonctionnelles
   3.1 Gestion des utilisateurs et authentification
        3.1.1 Inscription (FR-001)
        3.1.2 Authentification MFA (FR-002)
        3.1.3 Gestion des profils (FR-003)
        3.1.4 Rôles et permissions (FR-004)
        3.1.5 Délégation (FR-005)
   3.2 Gestion des parcelles
        3.2.1 CRUD parcelles (FR-010)
        3.2.2 Import cadastral (FR-011)
        3.2.3 Analyse de sol (FR-012)
        3.2.4 Historique cultural (FR-013)
   3.3 Surveillance satellitaire
        3.3.1 Acquisition automatique (FR-020)
        3.3.2 Calcul d'indices (FR-021)
        3.3.3 Détection de changements (FR-022)
        3.3.4 Archives historiques (FR-023)
        3.3.5 Alertes automatiques (FR-024)
   3.4 Intelligence artificielle
        3.4.1 Prédiction des rendements (FR-030)
        3.4.2 Détection des maladies (FR-031)
        3.4.3 Recommandations culturales (FR-032)
        3.4.4 Prévision des risques (FR-033)
        3.4.5 Traitement du langage (chatbot) (FR-034)
   3.5 Gestion de l'eau
        3.5.1 Suivi des forages (FR-040)
        3.5.2 Qualité de l'eau (FR-041)
        3.5.3 Barrages et retenues (FR-042)
        3.5.4 Bilan hydrique (FR-043)
        3.5.5 Alertes sécheresse (FR-044)
   3.6 Rapports et export
        3.6.1 Génération automatique (FR-050)
        3.6.2 Templates personnalisables (FR-051)
        3.6.3 Export multi-format (FR-052)
        3.6.4 Planification (FR-053)
   3.7 Centre de commandement
        3.7.1 Cartographie temps réel (FR-060)
        3.7.2 Tableaux de bord (FR-061)
        3.7.3 Alertes multi-niveaux (FR-062)
        3.7.4 Gestion de crise (FR-063)
        3.7.5 Communication (FR-064)
   3.8 Synchronisation mobile/desktop
        3.8.1 Mode hors ligne (FR-070)
        3.8.2 Sync automatique (FR-071)
        3.8.3 Résolution conflits (FR-072)

4. Exigences non fonctionnelles
   4.1 Performance (NF-001 à NF-010)
   4.2 Sécurité (NF-011 à NF-030)
   4.3 Disponibilité (NF-031 à NF-035)
   4.4 Scalabilité (NF-036 à NF-040)
   4.5 Maintenabilité (NF-041 à NF-045)
   4.6 Portabilité (NF-046 à NF-050)
   4.7 Interopérabilité (NF-051 à NF-060)

5. Contraintes et standards
   5.1 Standards OGC (WMS, WFS, WMTS, STAC)
   5.2 Standards INSPIRE
   5.3 ISO 19100 (Information géographique)
   5.4 ISO 27001 (Sécurité)
   5.5 RGPD / Loi informatique et libertés

6. Interfaces externes
   6.1 Interface utilisateur
   6.2 Interface API REST
   6.3 Interface GraphQL
   6.4 Interface OGC
   6.5 Interface avec systèmes gouvernementaux
```

## 4.2 Diagrammes UML (disponibles en annexe)

| Diagramme | Description | Contenu |
|-----------|-------------|---------|
| **Cas d'utilisation** | Acteurs et fonctionnalités | 15 acteurs, 80+ use cases |
| **Classes** | Modèle de données complet | 45 classes, relations, attributs |
| **Séquences** | Flux d'interactions critiques | Auth, alerte, sync, IA, satellite |
| **Activité** | Processus métier | Création parcelle, alerte crise, rapport |
| **Composants** | Architecture microservices | 15 services, interfaces, dépendances |
| **Déploiement** | Infrastructure physique | 3 datacenters, network, K8s clusters |
| **États-transitions** | Cycles de vie | Parcelle, alerte, mission drone, rapport |

## 4.3 Architecture Cloud

### Architecture multi-cloud souveraine

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    CLOUD SOUVERAIN NATIONAL                               │
│                                                                           │
│  ┌─────────────────────┐    ┌─────────────────────┐                     │
│  │   DATACENTER A      │    │   DATACENTER B      │                     │
│  │   (Région Nord)     │    │   (Région Sud)      │                     │
│  │                     │    │                     │                     │
│  │  ┌───────────────┐  │    │  ┌───────────────┐  │                     │
│  │  │ K8s Prod      │  │    │  │ K8s DRP       │  │                     │
│  │  │ 64 nodes      │  │    │  │ 32 nodes       │  │                     │
│  │  │ 256 vCPU      │  │    │  │ 128 vCPU       │  │                     │
│  │  │ 1 TB RAM      │  │    │  │ 512 GB RAM     │  │                     │
│  │  │ 4× A100 GPU   │  │    │  │ 2× A100 GPU    │  │                     │
│  │  │ 100 TB NVMe   │  │    │  │ 50 TB NVMe     │  │                     │
│  │  └───────────────┘  │    │  └───────────────┘  │                     │
│  │                     │    │                     │                     │
│  │  ┌───────────────┐  │    │  ┌───────────────┐  │                     │
│  │  │ K8s Dev/Stag  │  │    │  │ K8s DRP Test  │  │                     │
│  │  │ 16 nodes      │  │    │  │ 8 nodes        │  │                     │
│  │  └───────────────┘  │    │  └───────────────┘  │                     │
│  └─────────────────────┘    └─────────────────────┘                     │
│                                                                           │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │  EDGE (100+ sites régionaux)                                       │  │
│  │  K3s cluster, 4 nodes/site, local PostGIS, cache Redis            │  │
│  │  Sync asynchrone vers datacenter A via VPN chiffré                │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│                                                                           │
│  Hyperscaler : OVHcloud (France) / Outscale (France) / NumSpot (France) │
│  Certification : SecNumCloud (ANSSI)                                     │
└─────────────────────────────────────────────────────────────────────────┘
```

### Estimation des ressources

| Ressource | Dev/Staging | Production | DRP | Total |
|-----------|-------------|------------|-----|-------|
| Nodes K8s | 16 | 64 | 32 | 112 |
| vCPU | 64 | 256 | 128 | 448 |
| RAM | 256 GB | 1 TB | 512 GB | 1.75 TB |
| GPU (A100) | 1 | 4 | 2 | 7 |
| Stockage NVMe | 20 TB | 100 TB | 50 TB | 170 TB |
| Stockage HDD | 50 TB | 200 TB | 100 TB | 350 TB |
| Base de données | PostgreSQL 16 (3 nodes) | PostgreSQL 16 (5 nodes + 2 standby) | 3 nodes | 13 nodes |
| Cache Redis | 3 nodes | 6 nodes (cluster) | 3 nodes | 12 nodes |
| Kafka | 3 brokers | 6 brokers | 3 brokers | 12 brokers |

## 4.4 Architecture IA

### Serveur d'inférence

```
┌──────────────────────────────────────────────────────────────────────────┐
│                      PLATE-FORME IA / ML                                  │
│                                                                           │
│  ┌─────────────────────┐    ┌─────────────────────┐                     │
│  │ TRAINING CLUSTER     │    │ INFERENCE CLUSTER   │                     │
│  │                      │    │                      │                     │
│  │ 4× DGX A100 (80GB)  │    │ Triton Inference     │                     │
│  │ 8 GPU par node       │    │ Server (16 GPU A100) │                     │
│  │ NVLink + InfiniBand  │    │ Load balancing GPU   │                     │
│  │                      │    │ Autoscaling (K8s)    │                     │
│  └──────────────────────┘    └──────────────────────┘                     │
│                                                                           │
│  ┌─────────────────────┐    ┌─────────────────────┐                     │
│  │ MODEL REGISTRY       │    │ FEATURE STORE       │                     │
│  │                      │    │                      │                     │
│  │ MLflow + DVC         │    │ Feast + Redis       │                     │
│  │ Versioning modèles   │    │ Features temps réel  │                     │
│  │ A/B testing          │    │ Historical features  │                     │
│  └──────────────────────┘    └──────────────────────┘                     │
│                                                                           │
│  ┌─────────────────────┐    ┌─────────────────────┐                     │
│  │ DATA PIPELINE        │    │ MONITORING           │                     │
│  │                      │    │                      │                     │
│  │ Airflow + Spark      │    │ WhyLogs + Evidently  │                     │
│  │ Feature engineering  │    │ Data drift           │                     │
│  │ Batch predictions    │    │ Model drift          │                     │
│  └──────────────────────┘    └──────────────────────┘                     │
└──────────────────────────────────────────────────────────────────────────┘
```

### Modèles déployés

| Modèle | Type | Version | Taille | Latence | Fichier(s) |
|--------|------|---------|--------|---------|------------|
| YOLOv12 | Object detection | v12.0 | 250 MB | <50ms | `models/yolov12_agri.pt` |
| SegFormer | Segmentation | B3 | 350 MB | <100ms | `models/segformer_b3_agri.pth` |
| EfficientNet-V2 | Classification | Large | 200 MB | <30ms | `models/efficientnetv2_agri.pth` |
| ResNet-50 + FPN | Feature extraction | v1 | 180 MB | <40ms | `models/resnet50_fpn_agri.pth` |
| LSTM (yield) | Time series | v2 | 50 MB | <10ms | `models/lstm_yield_v2.pt` |
| XGBoost (drought) | Ensemble | v1 | 100 MB | <5ms | `models/xgb_drought_v1.json` |
| Prophet (seasonal) | Statistical | NA | NA | <20ms | `models/prophet_seasonal.pkl` |
| Sentence-BERT | NLP (RAG) | all-MiniLM-L6-v2 | 80 MB | <100ms | `models/sbert_mini` |

## 4.5 Architecture GIS

### Serveurs cartographiques

| Service | Technologie | Usage | Endpoint |
|---------|-------------|-------|----------|
| **WMS** | GeoServer 2.26 | Cartes dynamiques | `/geoserver/wms` |
| **WFS** | GeoServer 2.26 | Données vectorielles | `/geoserver/wfs` |
| **WMTS** | GeoServer + Cloud Optimized | Tuiles pré-rendues | `/geoserver/gwc` |
| **Vector Tiles** | PostGIS + Tippecanoe + Martin | Tuiles vectorielles fluides | `/tiles/{z}/{x}/{y}.pbf` |
| **STAC API** | stac-fastapi + pgstac | Catalogue d'images satellites | `/stac/search` |
| **OGC API Features** | pygeoapi | API moderne OGC | `/collections` |
| **COG Server** | titiler + rio-tiler | Cloud Optimized GeoTIFF | `/cog/tiles` |

### Données géographiques

| Couche | Source | Format | Volume | Mise à jour |
|--------|--------|--------|--------|-------------|
| Orthophoto (25 cm) | IGN | COG | 5 TB | 3 ans |
| MNT (5m) | IGN | COG | 500 GB | 5 ans |
| Parcelles cadastrales | DGFiP | PostGIS | 10 GB | Annuelle |
| Cultures annuelles | RPG | PostGIS | 2 GB | Annuelle |
| Géologie 1:50k | BRGM | PostGIS | 5 GB | 10 ans |
| Aquifères | BRGM | PostGIS | 1 GB | 5 ans |
| Forages | BSS | PostGIS | 200 MB | Continue |
| Infrastructures | IGN | PostGIS | 3 GB | Annuelle |
| Sentinel-2 archives | THEIA/PEPS | COG + STAC | 20 TB | Continue |
| Sentinel-1 archives | THEIA/PEPS | COG + STAC | 15 TB | Continue |

## 4.6 Plan de Cybersécurité

### Phases de déploiement

```
Phase 1 (Année 1) — Fondations sécurisées
├── Mise en place WAF + API Gateway
├── Authentification MFA (TOTP)
├── Chiffrement TLS 1.3 + mTLS inter-services
├── Hardening Kubernetes (CIS Benchmark)
├── SAST/DAST dans CI/CD
├── Gestion des secrets (Vault)
└── Formation sensibilisation (100 personnes)

Phase 2 (Année 2) — Maturité
├── SOC 24/7 (6 analystes L1/L2, 2 analystes L3)
├── SIEM (Wazuh + Elastic)
├── EDR sur tous les endpoints
├── Zero Trust (OPA + mTLS + device posture)
├── ISO 27001 — Certification
├── Tests d'intrusion trimestriels
├── Bug bounty program
└── PKI interne

Phase 3 (Année 3) — Résilience
├── Threat intelligence platform
├── SOAR (playbooks automatisés)
├── Purple team exercises
├── Tabletop exercises (scénarios crise)
├── Plan de continuité — tests semestriels
├── Certification ISO 27001 renouvellement
└── Audit externe annuel
```

### Budget cybersécurité

| Poste | Année 1 (k€) | Année 2 (k€) | Année 3 (k€) |
|-------|-------------|-------------|-------------|
| SOC (équipe + outils) | 800 | 1,200 | 1,200 |
| WAF + API Gateway | 150 | 50 | 50 |
| SIEM (licences + infra) | 200 | 100 | 100 |
| EDR (500 endpoints) | 120 | 120 | 120 |
| Vault Enterprise | 60 | 60 | 60 |
| PKI | 80 | 20 | 20 |
| Tests d'intrusion (x4/an) | 120 | 120 | 120 |
| Bug bounty | 50 | 100 | 150 |
| Formations | 100 | 80 | 80 |
| ISO 27001 (audit + conseil) | 150 | 80 | 80 |
| **Total cybersécurité** | **1,830** | **1,930** | **1,980** |

## 4.7 Roadmap 5 Ans

```
ANNÉE 1 : TRANSITION (2026-2027)
├── Trimestre 1-2
│   ├── Audit de sécurité complet — TERMINÉ
│   ├── Correction des vulnérabilités critiques (12 items)
│   ├── Migration base de données PostgreSQL/PostGIS
│   └── Mise en place CI/CD + tests automatisés
├── Trimestre 3-4
│   ├── Architecture microservices (auth, parcelle, culture)
│   ├── Déploiement K8s (dev/staging)
│   ├── MFA + RBAC + IAM
│   └── Dashboard ministère → MVP

ANNÉE 2 : CONSOLIDATION (2027-2028)
├── Microservices satellite + IA + alerte
├── Intégration Sentinel-1/2 en continu
├── Modèles IA (YOLOv12, SegFormer) → production
├── Centre de commandement → MVP
├── Application mobile → v1
├── API OGC + STAC → publication
├── Certification ISO 27001
└── 10 régions pilotes

ANNÉE 3 : DÉPLOIEMENT NATIONAL (2028-2029)
├── 24 régions → couverture nationale
├── 500 stations météo IoT déployées
├── 200 caméras intelligentes
├── Drones → flotte de 20 appareils
├── 350 municipalités connectées
├── Portail citoyen → v1
├── Interconnexion ministères (API nationales)
└── Tests charge 10 000 utilisateurs concurrents

ANNÉE 4 : OPTIMISATION (2029-2030)
├── IA multi-modale (satellite + drone + terrain)
├── Modèles prédictifs → précision ±3%
├── Edge computing → 100 sites régionaux
├── Détection automatique des changements → temps réel
├── 50+ barrages → monitoring temps réel
├── Plan national d'adaptation climatique
└── Ouverture API partenaire (startups, recherche)

ANNÉE 5 : SOUVERAINETÉ (2030-2031)
├── Cloud souverain → migration complète
├── Intelligence artificielle souveraine (LLM national)
├── Jumeau numérique national (Digital Twin)
├── Infrastructure quantique → préparation
├── Certifications (ISO 27001:2030, NIST CSF 3.0)
└── Rayonnement international → export aux pays partenaires
```

## 4.8 Budget Estimatif

### Budget total sur 5 ans : 42-58 M€

```
POSTE                       ANNÉE 1    ANNÉE 2    ANNÉE 3    ANNÉE 4    ANNÉE 5      TOTAL
──────                      ───────    ───────    ───────    ───────    ───────      ─────
INFRASTRUCTURE
├── Cloud (OVH/Outscale)     1 200      2 000      2 500      2 800      3 000     11 500
├── Réseau (VPN+Fibre)         300        200        200        150        150      1 000
├── Équipements (serveurs)     800        400        300        200        200      1 900
├── Stockage (NAS/S3)          200        200        200        200        200      1 000
├── GPU (A100/H100)          1 200        600        400      1 200        600      4 000
                              ─────      ─────      ─────      ─────      ─────     ─────
SOUS-TOTAL INFRA             3 700      3 400      3 600      4 550      4 150     19 400

DÉVELOPPEMENT
├── Équipe (40 devs)         2 400      3 200      3 200      2 400      2 400     13 600
├── Architecture              400        200        200        100        100      1 000
├── UI/UX                     200        150        100         50         50        550
├── IA/ML                     600        800        800        600        600      3 400
├── SIG/GIS                   400        400        200        200        100      1 300
├── Mobile                    200        300        200        100         50        850
├── Sécurité                  200        200        200        200        200      1 000
                              ─────      ─────      ─────      ─────      ─────     ─────
SOUS-TOTAL DÉVELOPPEMENT     4 400      5 250      4 900      3 650      3 500     21 700

IOT / TERRAIN
├── Stations météo (500)        -        1 000      1 500        500         -      3 000
├── Capteurs hydrologiques      -          500        500        300         -      1 300
├── Caméras intelligentes       -          500        750        250         -      1 500
├── Drones (flotte 50)          -        2 000      2 000        500         -      4 500
├── Piézomètres (500)           -          750        500        250         -      1 500
                              ─────      ─────      ─────      ─────      ─────     ─────
SOUS-TOTAL TERRAIN               -       4 750      5 250      1 800          -     11 800

FRAIS DE FONCTIONNEMENT
├── SOC                       800       1 200      1 200      1 200      1 200      5 600
├── Support / Maintenance      300        500        600        700        800      2 900
├── Formations                 200        150        100        100        100        650
├── Certifications             300        200        200        200        200      1 100
├── Assurance cyber            100        100        150        150        150        650
├── Audit / Conseil            200        150        150        100        100        700
                              ─────      ─────      ─────      ─────      ─────     ─────
SOUS-TOTAL FONCTIONNEMENT    1 900      2 300      2 400      2 450      2 550     11 600

                              ─────      ─────      ─────      ─────      ─────     ─────
TOTAL (k€)                  10 000     15 700     16 150     12 450     10 200     64 500
TOTAL (M€)                     10         16         16         12         10         65
```

> **Note :** Le budget total estimé est de **65 M€ sur 5 ans**, avec un pic
> à 16 M€ en années 2-3 (déploiement terrain + IoT). Ce budget inclut
> l'infrastructure cloud souveraine, les ressources humaines (40 ETP
> développement, SOC 24/7), l'acquisition d'équipements (drones, capteurs,
> GPU), et les frais de fonctionnement.

## 4.9 Plan de Déploiement National

### Stratégie de déploiement

```
Phase Pilote (M6-M12)
├── 3 régions : Nord, Centre, Sud
├── 50 municipalités
├── 500 agriculteurs pilotes
├── 10 géologues / hydrologues
├── Validation des modèles IA
└── Feedback → itération

Phase Extension (M12-M24)
├── +7 régions (total 10)
├── +300 municipalités (total 350)
├── +5 000 agriculteurs
├── +100 géologues / experts
├── Centres de commandement régionaux
├── Intégration ministères (API)
└── Formation générale (e-learning)

Phase Généralisation (M24-M36)
├── 24 régions → 100% couverture
├── 350+ municipalités
├── 10 000+ agriculteurs
├── 200+ géologues / experts
├── 15 centres de recherche
├── Portail citoyen → grand public
└── Ouverture API partenaires

Phase Souveraineté (M36-M60)
├── Cloud souverain → 100% données nationales
├── Edge computing → 100 sites
├── IA souveraine (LLM national)
├── Jumeau numérique
├── Export → pays partenaires
└── Rayonnement international
```

### Infrastructure régionale

```
┌─────────────────────────────────────┐
│   CENTRE NATIONAL (Paris)            │
│   Datacenter A (prod) + B (DRP)     │
│   Centre de Commandement National    │
│   SOC 24/7                           │
└──────────────┬──────────────────────┘
               │
     ┌─────────┴─────────┐
     │   VPN (IPSec)      │
     │   Chiffré AES-256  │
     └───────────────────┘
               │
     ┌─────────┴─────────────────────────────┐
     │   CENTRES RÉGIONAUX (24)               │
     ├────────────────────────────────────────┤
     │ Chaque centre :                        │
     │ • Edge server K3s (4 nodes)           │
     │ • Cache Redis local                   │
     │ • Stockage 20 TB NVMe                 │
     │ • PostGIS replica (read-only)         │
     │ • Connexion VSAT (secours)            │
     │ • 5-10 postes de travail              │
     │ • Écran de supervision 4×2 m          │
     └────────────────────────────────────────┘
```

## 4.10 Plan de Maintenance

### Maintenances préventives

| Type | Fréquence | Fenêtre | Impact |
|------|-----------|---------|--------|
| Correctifs sécurité | Continue (24h SLA) | Hors production | Aucun |
| Mise à jour OS | Mensuelle | Dimanche 2h-6h | <5 min |
| Mise à jour base | Trimestrielle | Samedi 22h-4h | <15 min |
| Mise à jour K8s | Semestrielle | Week-end planifié | <30 min |
| Mise à jour GPU driver | Annuelle | Maintenance planifiée | <2h |
| Test de charge | Trimestriel | Hors production | Aucun |
| Test d'intrusion | Trimestriel | Hors production | Aucun |

### SLA

| Niveau | Temps de réponse | Temps de résolution |
|--------|-----------------|---------------------|
| Critique (P1) | <15 min | <4h |
| Élevé (P2) | <30 min | <8h |
| Moyen (P3) | <2h | <48h |
| Faible (P4) | <8h | <5 jours |

### Équipe de maintenance

| Rôle | Effectif | Compétences |
|------|----------|-------------|
| Admin K8s / DevOps | 3 | CKA, Helm, ArgoCD, Prometheus |
| DBA PostgreSQL/PostGIS | 2 | Performance, réplication, backup |
| Développeur backend | 3 | FastAPI, Python, NestJS |
| Développeur frontend | 2 | React, Next.js, TypeScript, Leaflet |
| IA/ML Engineer | 2 | PyTorch, MLOps, computer vision |
| SIG/GIS Engineer | 2 | GeoServer, PostGIS, QGIS |
| Sécurité (SOC) | 8 (4 shifts) | Wazuh, Suricata, forensic |
| Support N1/N2 | 4 | Support téléphonique 12h/7j |
| **Total** | **26** | |

## 4.11 Plan de Continuité d'Activité (PCA)

### Objectifs

| Métrique | Cible | Mesure |
|----------|-------|--------|
| **RTO** (Recovery Time Objective) | <2h | Temps pour rétablir service critique |
| **RPO** (Recovery Point Objective) | <15 min | Perte de données maximale acceptable |
| **SLA minimum** | 99.9% | Disponibilité minimale en mode dégradé |
| **Capacité dégradée** | 70% | Fonctionnalités essentielles maintenues |

### Scénarios de continuité

| Scénario | Impact | Activation | Procédure |
|----------|--------|------------|-----------|
| **Panne datacenter A** | Arrêt complet | Automatique (health check) | Bascule vers DC B (RTO <30 min) |
| **Cyberattaque** | Arrêt préventif | Manuelle (SOC) | Isolation, restauration backup |
| **Catastrophe naturelle** | Perte site principal | Manuelle (cellule crise) | Activation DRP site distant |
| **Panne réseau nationale** | Perte connectivité | Automatique | Bascule VSAT + 4G, mode dégradé |
| **Panne applicative** | Dysfonctionnement | Automatique + manuelle | Rollback version précédente |

### Procédure de bascule

```
ALERTE (Panne détectée)
    │
    ├─▶ Qualification (2 min)
    │       │
    │       ├─▶ Mineure → ticket, horaires normaux
    │       │
    │       └─▶ Critique → activation PCA
    │               │
    │               ├─▶ Notification cellule crise (5 min)
    │               │
    │               ├─▶ Bascule DNS + Load Balancer → DC B (5 min)
    │               │
    │               ├─▶ Démarrage services standby (10 min)
    │               │
    │               ├─▶ Validation fonctionnelle (5 min)
    │               │
    │               └─▶ Reprise d'activité (confirmée)
    │
    └─▶ Post-mortem (<72h)
```

## 4.12 Plan de Reprise Après Sinistre (PRA)

### Stratégie de backup

| Données | Type | Fréquence | Rétention | Stockage |
|---------|------|-----------|-----------|----------|
| Base PostgreSQL | Full | Quotidienne (2h) | 30 jours | NAS + Glacier |
| Base PostgreSQL | WAL | Continue (15 min) | 7 jours | NAS |
| Objets S3 (images) | Full | Hebdomadaire | 90 jours | Glacier |
| Objets S3 | Incrémental | Quotidien | 90 jours | Glacier |
| Configuration K8s | Git (ArgoCD) | Continue | Illimité | Git + backup |
| Certificats PKI | Full | Mensuelle | 5 ans | HSM + coffre |

### Infrastructure de reprise

```
┌─────────────────────────────────────────────────────────────────────────┐
│                  PLAN DE REPRISE APRÈS SINISTRE                          │
│                                                                           │
│  SITE A (PRIMAIRE)          │  SITE B (SECOURS)      │  SITE C (FROID)   │
│  Datacenter Nord            │  Datacenter Sud        │  Région distante  │
│                              │                         │                   │
│  [ACTIF]  Production        │  [STANDBY] Chaud        │  [FROID] Backup   │
│  - K8s prod                 │  - K8s standby (32 n.)  │  - Données froides│
│  - PostgreSQL primaire      │  - PostgreSQL replica   │  - Archives       │
│  - Kafka brokers            │  - Kafka replica        │  - Backups        │
│  - GPU inference            │  - GPU (réduit)         │                   │
│  - API Gateway              │  - API Gateway (standby)│                   │
│  - SOC                      │  - Monitoring           │                   │
│                              │                         │                   │
│  Réplication synchrone ◀───▶│  Backup asynchrone ────▶│                   │
│  (RPO = 0)                  │  (RPO = 15 min)         │  (RPO = 24h)      │
└─────────────────────────────────────────────────────────────────────────┘
```

### Procédure de reprise

```
SINISTRE DÉCLARÉ
    │
    ├─▶ 1. ÉVALUATION (15 min)
    │       ├─▶ Confirmation sinistre (équipe ops)
    │       ├─▶ Périmètre impacté
    │       └─▶ Décision activation PRA
    │
    ├─▶ 2. BASCULE (30 min)
    │       ├─▶ Réplication DNS (TTL réduit)
    │       ├─▶ Promotion replica PostgreSQL
    │       ├─▶ Démarrage services standby
    │       ├─▶ Vérification intégrité données
    │       └─▶ Tests fonctionnels automatisés
    │
    ├─▶ 3. REPRISE (1h)
    │       ├─▶ Ouverture accès utilisateurs
    │       ├─▶ Activation monitoring + alerting
    │       ├─▶ Communication (utilisateurs, ministères)
    │       └─▶ Mode dégradé → normal
    │
    └─▶ 4. RETOUR (24-72h)
            ├─▶ Réparation site A (expertise)
            ├─▶ Test réintégration site A
            ├─▶ Bascule retour (si site A rétabli)
            └─▶ Post-mortem + mesures correctives
```

### Tests PRA

| Test | Fréquence | Type | Participants |
|------|-----------|------|-------------|
| Bascule base | Mensuelle | Automatisé | DBA |
| Bascule K8s | Trimestrielle | Semi-automatisé | DevOps |
| Restauration backup | Trimestrielle | Automatisé + manuel | DBA + Ops |
| Tabletop exercise | Semestrielle | Simulation | Tous |
| Full DRP test | Annuelle | Réel | Tous départements |
| Escalade crise | Annuelle | Simulation | Direction + SOC |

---

# Annexes

## A. Glossaire

| Terme | Définition |
|-------|-----------|
| COG | Cloud Optimized GeoTIFF — format raster optimisé pour l'accès HTTP |
| CSP | Content Security Policy — en-tête HTTP de sécurité |
| DRP | Disaster Recovery Plan — plan de reprise après sinistre |
| GIST | Index spatial PostgreSQL (Generalized Search Tree) |
| IAM | Identity and Access Management — gestion des identités et accès |
| IDOR | Insecure Direct Object Reference — vulnérabilité d'accès direct |
| MFA | Multi-Factor Authentication — authentification multi-facteurs |
| NBR | Normalized Burn Ratio — indice de brûlage |
| NDVI | Normalized Difference Vegetation Index — indice de végétation |
| OGC | Open Geospatial Consortium — standards géospatiaux |
| OPA | Open Policy Agent — moteur de politiques |
| PRA | Plan de Reprise après Sinistre |
| RPO | Recovery Point Objective — perte de données maximale acceptable |
| RTO | Recovery Time Objective — temps de reprise maximal |
| SAST | Static Application Security Testing — analyse statique |
| SIEM | Security Information and Event Management |
| SOC | Security Operations Center |
| SPA | Single Page Application — application web monopage |
| SSRF | Server-Side Request Forgery — vulnérabilité requête serveur |
| STAC | SpatioTemporal Asset Catalog — catalogue spatio-temporel |
| WAF | Web Application Firewall — pare-feu applicatif |

## B. Références

- NIST SP 800-207 : Zero Trust Architecture
- NIST Cybersecurity Framework 2.0
- ISO 27001:2022 — Information Security Management
- OGC API Standards (WMS 1.3.0, WFS 2.0.0, WMTS 1.0.0)
- INSPIRE Directive 2007/2/EC
- RGPD Règlement (UE) 2016/679
- ANSSI — Guide de sécurisation des APIs REST
- ANSSI — Recommandations de sécurité relatives à TLS
- CIS Benchmarks for Kubernetes

## C. Sigles ministères

| Sigle | Ministère |
|-------|-----------|
| MAA | Ministère de l'Agriculture et de l'Alimentation |
| MTECT | Ministère de la Transition Écologique |
| MTE | Ministère des Territoires (Équipement) |
| MINDEF | Ministère des Armées |
| MI | Ministère de l'Intérieur |
| MESRI | Ministère de l'Enseignement Supérieur et de la Recherche |

---

*Document généré dans le cadre de l'audit de transformation NAIP. Juin 2026.*
*Classification : CONFIDENTIEL – Diffusion restreinte aux destinataires listés.*
