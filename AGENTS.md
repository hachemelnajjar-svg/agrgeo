# AgroGeo — Anchored Summary

## Goal
Consolider AgroGeo en un serveur Python unifié + build desktop standalone (PyInstaller) avec auth complète, persistance SQLite + JSON, validation renforcée.

## Evolution du codebase
- **Deux backends coexistent** : `server.py` (JSON + dict mémoire, ~1300 lignes) et `agrogeo_backend.py` (SQLite + dict mémoire, ~1060 lignes)
- `server.py` est l'implémentation la plus récente (mise à jour 21/06/2026) avec auth complète et CORS large
- `agrogeo_backend.py` (20/06/2026) avait 4 bugs critiques identifiés et corrigés (voir ci-dessous)
- La version fixée d'`agrogeo_backend.py` (SQLite + sessions persistantes + import JSON automatique) est recommandée car plus robuste

## Bugs corrigés dans `agrogeo_backend.py`
1. **BUG 1 — Base SQLite vide au premier lancement** : `_load_users()` lisait `agrogeo.db` sans jamais importer `users.json`. Résultat : aucun utilisateur dans la base dès le premier démarrage → tout login échouait. **Fix** : `_import_users_json()` qui peuple SQLite depuis `users.json` si la base est vide (appelé après `_init_db()`).
2. **BUG 2 — Sessions perdues au redémarrage** : `SESSIONS = {}` était un simple dictionnaire mémoire, vidé à chaque arrêt du serveur. Résultat : les tokens de connexion ne survivaient pas au redémarrage → les utilisateurs devaient se reconnecter. **Fix** : table `sessions` dans SQLite (`session_id`, `email`, `created_at`) + `_save_session()` et `_load_sessions()` au démarrage.
3. **BUG 3 — NameError sur upload d'image (ligne 969)** : `"filename": filename` référençait une variable inexistante (`filename` n'était jamais définie, les variables réelles étant `raw_filename` et `safe_name`). Résultat : crash 500 sur tout upload d'image. **Fix** : `"filename": safe_name`.
4. **BUG 4 — log_message corrompu (ligne 274)** : `super().log_message(format, *args)` passait la fonction built-in Python `format` au lieu du paramètre `msg_format`. Résultat : les logs affichaient un objet fonction au lieu du message. **Fix** : `super().log_message(msg_format, *args)`.
5. **BUG 5 — now_iso() appelée avant sa définition** : `_import_users_json()` appelait `now_iso()` comme fallback pour `created_at`, mais `now_iso()` était définie 70 lignes plus bas dans le fichier. Résultat : `NameError: name 'now_iso' is not defined` au démarrage. **Fix** : déplacement de `now_iso()` avant `_init_db()` dans le fichier.

## Bugs corrigés dans `server.py`
- Ligne 375 : `return` prématuré bloquait le serving de fichiers statiques (Forages, Water quality, SPA fallback).
- Ligne 43 : `os.makedirs(UPLOADS_DIR, exist_ok=True)` dupliqué supprimé.
- Ligne 688 : admin pending sans token → 401 (était 403).
- Ligne 906-907 : validation email regex + limite 254 caractères.

## Frontend
- `Login.tsx` : `handleLogin` utilise `useAuthStore.getState().login()` au lieu d'appel `api.post()` direct + vérification `store.error`.
- BaseURL client : `''` (même origine, pas de proxy Vite).
- Build TypeScript strict, nouveau hash `index-DpXhZOmU.js`.

## Desktop
- `agrogeo_desktop.spec` + `build_desktop.bat` → `dist/AgroGeo.exe` (9 MB, onefile PyInstaller).
- Frontend copié dans `dist/dist/` à côté de l'exe (fallback si lecture `_MEIPASS` impossible).

## Déploiement (21/06/2026)
- Backend actif : `agrogeo_backend.py` (PID 13776, http://localhost:8000/)
- Frontend compilé servi statiquement : index.html + `index-DpXhZOmU.js` (925 KB) + `index-BaYJdR5y.css` (16 KB)
- Base SQLite : `agrogeo.db` (recréée avec 16 utilisateurs importés de `users.json`)
- Sessions persistantes dans SQLite, survivent aux redémarrages
- Login admin : `75.hachemnajjar@gmail.com` / `admin` → 200 + token
- Serveur accessible sur `0.0.0.0:8000`, toutes les interfaces

## Tests
- `test_api.py` : 24 tests, tous verts, emails uniques par run (UUID).

## Architecture
- **Auth** : SHA256 (dette technique), tokens URL-safe via `secrets.token_urlsafe`, sessions SQLite/JSON.
- **Admin** : auto-approuvé `75.hachemnajjar@gmail.com`, endpoints GET `/admin/pending-users`, POST `/admin/approve/<email>`.
- **SMTP** : optionnel (console si `SMTP_PASS` vide).
- **CORS** : `Access-Control-Allow-Origin: *`.
- **Upload** : validation extension + taille max 20 MB + sanitization path.

## Dette technique identifiée
- SHA256 sans sel pour les mots de passe (migrer vers bcrypt/argon2).
- Rate-limiting absent sur endpoints auth (login, register, forgot-password).
- Pas de protection CSRF.
- Security headers manquants (Strict-Transport-Security, Content-Security-Policy).
- HTTPS non configuré.

## Prochaines étapes
1. Unifier les deux backends (`server.py` vs `agrogeo_backend.py`) — `agrogeo_backend.py` fixé est plus robuste (SQLite + sessions persistantes + import auto JSON).
2. Supprimer fichiers obsolètes : `backend_new/`, `build/agrogeo_backend/`, `build/AgroGeo/`.
3. Ajouter rate-limiting + bcrypt + CSRF + security headers.
