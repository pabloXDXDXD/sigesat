# User Auth Specification

**Purpose.** Flask-Login auth: login/logout, protected routes, seed user.

**Login Route.** MUST expose `GET|POST /auth/login` via `auth` blueprint. GIVEN correct credentials / WHEN `POST /auth/login` submitted / THEN user redirected to `/` (respects `next` param). GIVEN wrong password / WHEN submitted / THEN re-renders login with flash error.

**Logout Route.** MUST expose `GET /auth/logout`. GIVEN authenticated user / WHEN `GET /auth/logout` requested / THEN session cleared, redirect to login.

**Protected Routes.** Routes with `@login_required` MUST redirect unauthenticated requests to `/auth/login`. GIVEN no session / WHEN protected route accessed / THEN 302 redirect to `/auth/login?next=...`.

**Seed User.** MUST create default admin on first startup if DB empty. GIVEN empty database / WHEN `create_app()` initializes / THEN Usuario `admin` created with hashed password from `SEED_PASSWORD` env var (fallback `'admin'`).
