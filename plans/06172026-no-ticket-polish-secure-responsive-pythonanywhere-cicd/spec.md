# Polish, Secure, Responsive UI, and PythonAnywhere CI

## Why
CryptographyDB is live on PythonAnywhere but still has local-development artifacts, hardcoded secrets, sensitive user-data exposure, non-responsive layouts, and no GitHub deployment path. The project should be safe to publish on GitHub and maintainable enough for future UI/security enhancements.

## What
Clean and harden the Flask project, make the existing Jinja/CSS UI responsive across common screen sizes, move secrets out of source control, add GitHub Actions CI for pushes and pull requests, and document a free-account-safe manual PythonAnywhere deployment flow using `git pull`, dependency install, and Web-tab reload.

## Context

**Relevant files:**
- `app.py` — Flask routes, auth flow, MySQL access, session handling.
- `config.py` — currently stores MySQL config, Flask `SECRET_KEY`, and password pepper in source.
- `requirements.txt` — dependency lock input for local, CI, and PythonAnywhere installs.
- `cryptography.sql` — current schema dump includes real-looking emails and password hashes.
- `templates/index.html` — login/register screen.
- `templates/home.html` — logged-in table/register screen; currently exposes all users' email/password hashes.
- `templates/about.html`, `templates/member.html`, `templates/help.html` — authenticated content pages with duplicated header/layout markup.
- `static/css/index.css` — single stylesheet with fixed desktop layout and no responsive strategy.
- `static/js/index.js`, `static/js/home.js` — duplicated password toggle/strength behavior and homepage pagination behavior.
- `Myenv/`, `__pycache__/` — local generated artifacts that must not be versioned.

**Patterns to follow:**
- Keep Flask + Jinja templates; do not introduce React, Vite, Tailwind, Bootstrap, or a database ORM for this pass.
- Continue using parameterized MySQL queries through `flask_mysqldb`.
- Use `url_for('static', filename=...)` for static assets instead of relative `../static/...` paths.
- Preserve the educational theme: demonstrate hashing, salting, and peppering without exposing secrets.

**Key decisions already made:**
- Do not show the raw pepper, raw password, or raw `password + pepper` value anywhere.
- Replace the requested "Peppered Password" display with a current-user-only educational proof: own account data, stored hash, and a masked "pepper applied" indicator.
- Current-user identity must use `users.id` stored in session, not username, because usernames are not guaranteed unique.
- No database schema migration is required for the first pass.
- PythonAnywhere free account deployment is manual after CI passes: open a PythonAnywhere Bash console, run `git pull origin main` in the project folder, install requirements in the PythonAnywhere virtualenv, then reload from the Web tab.
- `python-dotenv` is allowed only to load local/PythonAnywhere `.env` files; `.env` itself must never be committed.
- This remains one large plan because the security, UI, and GitHub publishing work are coupled. Execute one task at a time with one commit per task; consider a fresh session after T2 or T3 if context gets crowded.

## Constraints

**Must:**
- Keep the app deployable on PythonAnywhere.
- Move all secrets and environment-specific config out of committed source.
- Add a `.gitignore` before publishing to GitHub.
- Repair or initialize a valid Git repository after `.gitignore` exists; the current `.git` directory is not usable.
- Remove sensitive data from committed SQL artifacts or replace with schema-only/fake data.
- Protect POST forms with CSRF.
- Ensure authenticated routes enforce access at the route level, not only through hidden UI.
- Make the UI usable from mobile through desktop without horizontal clipping or unreadable table overflow.
- Keep all runtime secrets in non-committed local/PythonAnywhere environment configuration, never in GitHub workflow YAML.
- Use these environment variable names: `MYSQL_HOST`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DB`, `SECRET_KEY`, `PEPPER`.
- Do not require PythonAnywhere SSH, API tokens, or deployment secrets for GitHub Actions in this pass.

**Must not:**
- Do not expose password hashes for all users.
- Do not expose the pepper or peppered plaintext value, even to the current user.
- Do not commit `.env`, Python virtualenvs, `__pycache__`, `.pyc`, API tokens, database passwords, or PythonAnywhere credentials.
- Do not add a frontend framework or broad redesign unrelated to responsiveness and clarity.
- Do not silently change the database schema.
- Do not auto-deploy before local checks pass.

**Out of scope:**
- Role-based admin system.
- Password reset/email verification.
- Full database migration framework.
- Rehosting away from PythonAnywhere.
- Major product redesign beyond polishing the existing educational app.
- Automatic CD from GitHub Actions to PythonAnywhere.
- PythonAnywhere API upload-based deployment automation.

## Risk

**Level:** 4

**Risks identified:**
- Live production deployment can break the currently hosted app → **Mitigation:** deploy through a clean GitHub branch, back up PythonAnywhere code/database first, configure PythonAnywhere against the new folder, and verify manually before replacing the old app path.
- Current repository contains hardcoded secret material and real-looking user data → **Mitigation:** rotate exposed secrets, remove sensitive dump data, add `.gitignore`, and keep `.env` local-only before first GitHub push.
- Showing "peppered password" would leak the global pepper by letting users compare their known password to the displayed value → **Mitigation:** show only the current user's stored hash plus masked "pepper applied" proof text.
- Adding CI before hygiene would validate a bad state → **Mitigation:** complete repo cleanup, config hardening, and minimum CI checks before relying on GitHub as source of truth.
- PythonAnywhere free accounts do not support the planned SSH deployment path → **Mitigation:** remove automatic CD from this pass and document manual `git pull`/reload deployment as the supported free-account workflow.
- `mysqlclient`/`Flask-MySQLdb` can fail to install on Linux CI without native MySQL headers → **Mitigation:** trim unused dependencies and install required runner system packages in CI before `pip install`.

**Pushback:**
- The raw "Peppered Password" column does not belong in the UI. Future-us will hate this because it teaches secret handling by leaking the secret. The safer demo is "hash generated from password + hidden pepper" with the pepper masked and only the current user's stored hash shown.
- This scope is big for one pass. It crosses UI, auth, secrets, repo hygiene, docs, and CI. Execute in task order and commit per task; do not jump straight to CI.
- Do not fake CD on a free PythonAnywhere account. CI plus manual deploy is the honest workflow here; automatic deployment belongs in a later plan if the hosting account/platform supports it.

## Tasks

### T1: Repository Hygiene and Environment Configuration
**Do:** Add `.gitignore`, add `.env.example`, remove generated/local artifacts from source control scope, repair or initialize a valid Git repository, trim unused dependencies, add `python-dotenv`, refactor `config.py` to read required settings from environment variables, and fail clearly when required production secrets are missing. Rotate `SECRET_KEY` and `PEPPER` outside the repo.
**Files:** `.gitignore`, `.env.example`, `config.py`, `requirements.txt`, `README.md`
**Verify:** `python -m py_compile app.py config.py`; `git status --short`; manual: confirm `.env`, `Myenv/`, `__pycache__/`, and `.pyc` files are ignored.

### T2: Authentication and Sensitive Data Hardening
**Do:** Remove debug prints, stop selecting/rendering password hashes for all users, store `user_id` in session on login/register, fetch current user by `users.id`, keep only current-user educational hash display, protect all POST routes with CSRF, guard `/registerFromHomepage` with authentication, normalize duplicate registration logic, and handle duplicate email/database errors without crashing.
**Files:** `app.py`, `templates/index.html`, `templates/home.html`, `requirements.txt`
**Verify:** `python -m py_compile app.py config.py`; manual: register, log in, log out, duplicate email attempt, direct unauthenticated POST to `/registerFromHomepage`, and confirm no pepper/plaintext is printed or rendered.

### T3: Template Structure and Responsive UI
**Do:** Add a shared base layout/partial structure, convert static paths to `url_for`, add viewport metadata, replace fixed absolute layout with responsive flow, make nav/header collapse or wrap cleanly, make forms fit mobile widths, and make the user hash/table area horizontally safe on small screens.
**Files:** `templates/base.html`, `templates/index.html`, `templates/home.html`, `templates/about.html`, `templates/member.html`, `templates/help.html`, `static/css/index.css`
**Verify:** Manual browser checks at 320px, 375px, 768px, 1024px, and desktop width; confirm no horizontal page overflow, clipped forms, or overlapping header/account controls.

### T4: Frontend JavaScript Consolidation
**Do:** Consolidate duplicated password toggle and strength logic into one shared script, make JS null-safe per page, keep pagination behavior only where the table exists, and avoid inline style mutation where CSS classes can carry state.
**Files:** `static/js/index.js`, `static/js/home.js`, templates that load scripts
**Verify:** Manual: password visibility toggle works on login/register/home forms, strength/match messages work, pages without forms have no console errors.

### T5: Clean SQL and Project Documentation
**Do:** Replace `cryptography.sql` with schema-only content, document local setup, PythonAnywhere environment setup, WSGI expectations, secret rotation, GitHub repository creation, first PythonAnywhere replacement, and the ongoing manual deployment loop: push to GitHub, wait for CI, open PythonAnywhere Bash, run `git pull origin main`, run `pip install -r requirements.txt` in the PythonAnywhere virtualenv, then reload from the Web tab.
**Files:** `cryptography.sql`, `README.md`
**Verify:** Manual: SQL file contains no real emails or password hashes; README explains how to set env vars and run locally without committing secrets.

### T6: GitHub Actions CI
**Do:** Add a CI workflow for pushes/pull requests that installs required Linux system packages, installs Python dependencies, and runs syntax/import checks. Use least-privilege workflow permissions and no `pull_request_target`. Do not add a PythonAnywhere deployment workflow in this pass.
**Files:** `.github/workflows/ci.yml`, `README.md`
**Verify:** GitHub Actions CI checks pass on GitHub; manual: after CI passes, update PythonAnywhere with the documented `git pull`/install/reload process and confirm the live app still logs in and renders responsive pages.

## Revision Log

### Rev 1 — June 17, 2026
**Change:** Tightened execution prerequisites and CI/CD contract.
**Reason:** Governance review found unresolved deployment method, missing valid Git prerequisite, ambiguous current-user identity, vague `.env` loading, CI dependency risk, and vague SQL cleanup.
**Updated Done criteria:** Added valid Git baseline, explicit env/secret names, SSH-based PythonAnywhere deployment requirement, and current-user identity via `users.id`.

### Rev 2 — June 17, 2026
**Change:** Replaced SSH-based PythonAnywhere deployment with GitHub Actions CI plus manual PythonAnywhere deployment.
**Reason:** The project is hosted on a free PythonAnywhere account, so SSH-based deployment is not available for this pass.
**Updated Done criteria:** Removed GitHub Actions deployment requirements and added README/manual verification for `git pull`, requirements install, and Web-tab reload.

### Rev 3 — June 17, 2026
**Change:** Restore the original visual design and limit UI work to responsiveness fixes.
**Reason:** The responsive UI task overreached by replacing the old design/style. The intended UI scope is preserving the original look while fixing mobile layout, overlapping table content, and login/register responsiveness.
**Updated Done criteria:** Existing UI responsiveness criterion remains, with explicit visual parity expectation: old background/card/nav/form styling should be preserved except where responsive fixes require small adjustments.

## Done
- [ ] `python -m py_compile app.py config.py` passes.
- [ ] Project can run locally with non-committed environment variables.
- [ ] Project has a valid Git repository after `.gitignore` is in place.
- [ ] `.gitignore` excludes `.env`, virtualenvs, caches, compiled files, and local-only artifacts.
- [ ] No committed file contains Flask secret key, pepper, database password, PythonAnywhere token, or real user credential data.
- [ ] Runtime config reads `MYSQL_HOST`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DB`, `SECRET_KEY`, and `PEPPER` from environment variables or a non-committed `.env`.
- [ ] Login, registration, logout, and authenticated pages still work.
- [ ] CSRF protection is active on POST forms.
- [ ] Session stores current user identity by `users.id`; current user can see only their own educational password-hash proof; no user can see the pepper or raw peppered password.
- [ ] UI works without clipping or horizontal page overflow at mobile, tablet, and desktop widths.
- [ ] GitHub Actions CI runs on push and pull request.
- [ ] README documents the free-account deployment loop: GitHub push, CI pass, PythonAnywhere Bash `git pull origin main`, requirements install, Web-tab reload, and live smoke test.
- [ ] Manual production replacement is verified after backing up the old PythonAnywhere app and database.
