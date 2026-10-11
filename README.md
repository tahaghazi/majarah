# Al-Majarah Lines Contracting — website

Corporate website for **خطوط المجرة للمقاولات / Al-Majarah Lines Contracting**.
Arabic-first (RTL) with English, fully CMS-managed through Django Admin.

| Part | Stack |
| --- | --- |
| `backend/` | Django 5.2 LTS · Django REST Framework · django-modeltranslation · drf-spectacular |
| `frontend/` | Nuxt 4 (SSR) · Vue 3 · TypeScript · Tailwind CSS 4 · @nuxtjs/i18n · Nuxt SEO modules |
| Database | SQLite for local development, PostgreSQL for production (switch with `DATABASE_URL`) |
| Media | Django storage API: local filesystem by default, any S3-compatible service with `MEDIA_STORAGE=s3` |

```
majarah/
├── backend/                Django project (owns data, content, validation, media, admin)
│   ├── config/             settings/{base,development,staging,production,test}.py, urls
│   ├── apps/
│   │   ├── core/           shared abstract models, upload validation, image renditions, API cache, errors
│   │   ├── users/          custom User model (ready for customer accounts / staff roles)
│   │   ├── company/        company profile, hours, social links, values/advantages, process,
│   │   │                   statistics, team, certifications
│   │   ├── website/        site settings (hero, CTA, SEO defaults, placeholder preview), page SEO, seed commands
│   │   ├── services/       services
│   │   ├── projects/       project categories, projects, gallery images
│   │   ├── testimonials/   client testimonials (consent-gated)
│   │   ├── contact/        contact / quote requests, spam protection, staff notifications
│   │   └── api/            versioned routing (/api/v1/) and page-level aggregate endpoints
│   ├── templates/admin/    admin brand skin
│   └── tests/              pytest suite
├── frontend/               Nuxt app (presentation only; talks to Django over HTTP)
│   ├── app/
│   │   ├── components/     layout/, ui/, home/, service/, project/, testimonial/, contact/
│   │   ├── composables/    useApi, useSite, usePageSeo, useContactForm, useDetailPage …
│   │   ├── pages/          index, about, services/[slug], projects/[slug], contact
│   │   ├── plugins/        v-reveal scroll animation directive
│   │   ├── types/          API types
│   │   └── utils/          formatting helpers
│   ├── i18n/locales/       ar.json, en.json (UI copy)
│   ├── public/brand/       logo assets extracted from the supplied artwork
│   ├── server/api/         dynamic sitemap source
│   └── tests/              Vitest (unit + Nuxt component tests)
├── brand/                  logo sources: transparent PNGs, vector SVGs (light + reversed) and the scripts that make them
└── docs/API.md             API reference
```

---

## Quick start (local development)

Requirements: Python 3.12+, Node 22+.

### 1. Backend

```bash
cd backend
python -m venv .venv
.venv/Scripts/activate            # Windows   (macOS/Linux: source .venv/bin/activate)
pip install -r requirements/development.txt
cp .env.example .env              # then set DJANGO_SECRET_KEY (see the file)
python manage.py migrate
python manage.py seed_content     # company name + clearly-flagged placeholder content
python manage.py createsuperuser
python manage.py runserver        # http://127.0.0.1:8000  (admin at /admin/, API docs at /api/docs/)
```

To see the site fully populated, run `python manage.py seed_demo_content`. It adds bilingual demo copy for the
company and services, 8 projects with generated architectural drawings and galleries, team members, certificates,
demo figures and testimonials. Every demo record is flagged as placeholder: it disappears from the public site as
soon as **Preview placeholder content** is switched off, and `seed_demo_content --clear` removes the demo records and
demo contact details. Contact details use reserved example values (`example.com`, an all-zero phone number).

Then `python manage.py seed_demo_photos` (needs internet) replaces the demo projects' and services' drawings with
CC0 construction photos from StockSnap and rawpixel, credited in [`docs/DEMO_PHOTO_CREDITS.md`](docs/DEMO_PHOTO_CREDITS.md).
These photos show other people's buildings: they only ever attach to placeholder records and must be replaced with
the company's own project photos before launch.

Add `?review` to any page URL to see which items are still placeholder/demo content.

### 2. Frontend

```bash
cd frontend
npm install                       # npm 11 blocks install scripts: run `npm approve-scripts esbuild` if prompted
cp .env.example .env
npm run dev                       # http://localhost:3000  (Arabic at /, English at /en)
```

### Using PostgreSQL locally

```bash
createdb majarah
# backend/.env
DATABASE_URL=postgres://USER:PASSWORD@localhost:5432/majarah
pip install "psycopg[binary]"
python manage.py migrate
```

---

## Frontend-only demo on Netlify (no backend)

By default, the frontend runs **without Django**:

- **Content:** it reads a saved snapshot of the API, `frontend/data/` (one JSON file per response and language), plus the
  images it references in `frontend/public/media/`. Each snapshot file is bundled as its own small chunk.
- **Pages:** `npm run generate` pre-renders every page (86 routes in both languages) as static HTML.
- **Forms:** the contact and quote forms post to **Netlify Forms**, which lists submissions under *Forms* in the Netlify
  dashboard. The hidden `NetlifyFormBlueprint` declares the fields to Netlify.

**Deploy:** in Netlify, go to *Add new site → Import an existing project → GitHub* and choose this repository. `netlify.toml`
sets the build: base `frontend`, command `npm run generate`, publish `dist`, Node 22. Then go to
*Site configuration → Forms* and enable **form detection**, and redeploy once so Netlify registers the form. Every push to
`main` redeploys.

**Vercel (current demo: https://majarah-theta.vercel.app):** generate locally, then deploy the output folder.

```bash
cd frontend
NUXT_PUBLIC_SITE_URL=https://majarah-theta.vercel.app NUXT_PUBLIC_FORM_ENDPOINT=https://formsubmit.co/ajax/<email> NUXT_PUBLIC_INDEXABLE=false npm run generate
npx vercel deploy .output/public --prod
```

Vercel has no form inbox, so `NUXT_PUBLIC_FORM_ENDPOINT` sends each enquiry to a form service. FormSubmit emails it to
`<email>`; the first submission triggers a one-time activation email. Formspree endpoints work too. Leave the variable
unset on Netlify to use Netlify Forms.

**Refresh the snapshot** after editing content in Django: with Django running, run
`cd frontend && node --experimental-strip-types scripts/snapshot-api.ts`, then commit `frontend/data` and
`frontend/public/media`.

**Back to the live API:** set `NUXT_PUBLIC_DATA_SOURCE=api` (and `NUXT_PUBLIC_API_BASE`) and build with `npm run build`.

## Public demo on Hugging Face Spaces (free, no card)

The root `Dockerfile` builds the whole demo as one container. Inside it, gunicorn runs Django on `127.0.0.1:8000` and the
Nuxt server forwards `/api/v1`, `/media`, `/admin` and `/static` to Django
(`frontend/server/middleware/django-proxy.ts`). The seeded demo database and CC0 photos are built into the image.

`deploy/huggingface/Dockerfile` is the same build, except that it fetches the code from this private GitHub repository at
build time. The public Space therefore contains only that one file, not the source.

1. **GitHub token:** go to GitHub → Settings → Developer settings → Fine-grained tokens → Generate new token.
   Set **Repository access** to *Only select repositories* → `majarah`, and **Permissions** to *Contents: Read-only*.
2. **Space:** go to [huggingface.co/new-space](https://huggingface.co/new-space). Choose SDK **Docker** → *Blank*, hardware
   **CPU basic (free)** and visibility **Public**.
3. **Secrets:** in the Space, open **Settings → Variables and secrets** and add these secrets: `GITHUB_TOKEN` (the token from
   step 1), plus `DJANGO_SUPERUSER_USERNAME` and `DJANGO_SUPERUSER_PASSWORD` for the admin login.
4. **Build file:** go to **Files → Add file → Upload files** and upload `deploy/huggingface/Dockerfile`. The build starts
   and takes about 10 minutes.
5. **Open it:** the site is at `https://<user>-<space>.hf.space`. Use this direct address for `/admin/`, because the
   admin can't be framed inside the huggingface.co page.

After pushing to `main`, choose **Settings → Factory rebuild** in the Space to deploy the new code.

Limits: a free Space sleeps after about 48 hours without visitors and wakes on the next visit. Admin edits are lost on each
restart or rebuild. Search indexing is disabled. This is a demo setup only.

`render.yaml` deploys the same image on Render, but Render requires a payment method on file.

## Demo on GitHub Codespaces

The repository includes a dev container (`.devcontainer/`) that runs the full demo in a free GitHub Codespace:

1. On GitHub: **Code → Codespaces → Create codespace on main**.
2. The first start takes about 5–10 minutes: it installs dependencies, migrates, seeds the demo content and CC0
   photos, and builds the Nuxt site. After that, the site opens on port **3000**.
3. To use the admin panel, create a login from the Codespace terminal with
   `cd backend && .venv/bin/python manage.py createsuperuser`, then open port **8000** at `/admin/`.
4. To share the demo, open the **Ports** tab and set port 3000 to **Public**; it is private by default.

In the Codespace, Nuxt serves the API and media through its own origin (`NUXT_API_PROXY_TARGET`), so visitors only need
port 3000. Logs are written to `/tmp/nuxt.log` and `/tmp/django.log`, and `bash .devcontainer/start.sh` restarts both
servers. Codespaces stop after about 30 minutes of inactivity and restart when reopened, so this is a demo
environment, not hosting. Search indexing is disabled there.

## Commands

| Where | Command | Purpose |
| --- | --- | --- |
| backend | `python -m pytest` | Test suite (268 tests: `pytest --cov=apps` for coverage) |
| backend | `ruff check . && ruff format .` | Lint and format |
| backend | `python manage.py seed_content` | Idempotent initial content (placeholders are flagged) |
| backend | `python manage.py seed_demo_content [--clear]` | Fill the site with flagged demo content, or remove it |
| backend | `python manage.py build_renditions [--force]` | (Re)generate responsive WebP image renditions |
| backend | `python manage.py spectacular --file schema.yml` | Export the OpenAPI schema |
| frontend | `npm run dev` | Dev server with HMR |
| frontend | `npm test` | Vitest: unit tests and component tests in a real Nuxt runtime |
| frontend | `npm run typecheck` | Strict TypeScript check (`vue-tsc`) |
| frontend | `npm run build` → `node .output/server/index.mjs` | Production build and server |

---

## Environment variables

Every secret and host-specific value comes from the environment. Documented templates:
[`backend/.env.example`](backend/.env.example) and [`frontend/.env.example`](frontend/.env.example).

**Backend (most important):**

| Variable | Notes |
| --- | --- |
| `DJANGO_SETTINGS_MODULE` | `config.settings.development` / `staging` / `production` |
| `DJANGO_SECRET_KEY` | Required. Never commit it. |
| `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS` | API host(s) |
| `DATABASE_URL` | Empty = SQLite. `postgres://…` for PostgreSQL |
| `CORS_ALLOWED_ORIGINS` | The Nuxt site origin(s) |
| `PUBLIC_MEDIA_BASE_URL` | Public origin for media URLs in API responses (e.g. `https://api.example.com`) |
| `MEDIA_STORAGE` + `AWS_*` | `s3` for any S3-compatible storage (AWS, Cloudflare R2, MinIO, DO Spaces) |
| `CACHE_URL` | Use Redis in production (`redis://…`) so throttling and the API cache are shared across workers |
| `EMAIL_URL`, `DEFAULT_FROM_EMAIL`, `CONTACT_NOTIFY_EMAILS` | New-enquiry notifications |
| `DJANGO_ADMIN_URL` | Move the admin off `/admin/` in production |
| `NUM_PROXIES` | Number of trusted reverse proxies, for correct client IPs |
| `API_THROTTLE_ANON`, `API_THROTTLE_CONTACT` | Rate limits (default 600/min, contact 5/hour per IP) |

**Frontend:** `NUXT_PUBLIC_API_BASE`, `NUXT_API_INTERNAL_BASE` (server-only, optional),
`NUXT_PUBLIC_SITE_URL`, and `NUXT_PUBLIC_INDEXABLE` (build time). No secrets ever go to Nuxt.

---

## Architecture notes

**API-first boundary.** Django owns data, validation, media and admin. Nuxt only renders. Each page makes one
aggregated request (`/pages/home/`, `/company/`, `/services/{slug}/` …) plus the shared `/site/` payload, which is
fetched once per locale. See [`docs/API.md`](docs/API.md); interactive docs are at `/api/docs/` in development.

**Languages.** Content fields are translated with django-modeltranslation (`title_ar`, `title_en`, shown as AR/EN tabs
in the admin). English falls back to Arabic when a translation is missing. The frontend sends `?lang=` and uses
@nuxtjs/i18n with `prefix_except_default`: Arabic at `/`, English at `/en`, with `dir`/`lang`, hreflang and canonical
links handled automatically. Layout uses CSS logical properties (`ms-`, `ps-`, `start-` …) so RTL/LTR mirror without
duplicated styles. Directional icons flip and arrow keys in the gallery follow the reading direction. Another
language means one more entry in `settings.LANGUAGES`, one in `nuxt.config.ts` → `i18n.locales`, and one locale JSON file.

**Caching.** API responses are cached per URL and language, and the cache key includes a content version that is
bumped on every save, so admin edits appear immediately. In production Nuxt pages are served stale-while-revalidate
(120 s). If the API is unreachable, pages still render (layout, navigation, error state) and return HTTP 503 so
crawlers retry instead of indexing an error.

**Images.** Uploads are validated by content (Pillow decode, decompression-bomb guard, size limit). Filenames are
replaced with UUIDs. On save, Django writes WebP renditions (480–2880 px) next to the original and the API returns
them as `srcset` with intrinsic width/height (no layout shift). The Node server needs no native image libraries, and
renditions work unchanged on S3 or a CDN.

**Contact pipeline.** Signed form token (≥ 3 s, ≤ 6 h old), honeypot field, link heuristics, and a per-IP throttle.
Attachments (PDF/DOCX/XLSX/images ≤ 10 MB) are content-sniffed and stored in **private** storage, downloadable only
by staff through the admin. Spam is stored with status *spam* for review. Staff get an email per genuine request.
The frontend shows success only after the API confirms (HTTP 201).

**Room to grow.** Add a Django app per domain (`blog`, `careers`, `news`, `quotes`) using `core` base models, and
register it under `/api/v1/`. `ContactRequest` already has `kind`, `status` and `internal_notes` for a quote/CRM
pipeline. The custom `User` model is in place for customer accounts.

---

## Brand assets

The supplied logo is a raster image, so the website uses a vector redraw made from it:

| File | Use |
| --- | --- |
| `logo-mark.svg`, `logo-wordmark.svg` | Original colours, for light backgrounds |
| `logo-mark-reversed.svg`, `logo-wordmark-reversed.svg` | Dark backgrounds (header, footer): navy lettering becomes ivory, blues and gold are lifted. Shapes unchanged |

Regenerate them with `python brand/extract_logo.py "<logo>.jpeg"` then `python brand/trace_mark.py`
(tooling only: `pip install vtracer numpy scipy pillow`). The mark's layers (`#mj-navy`, `#mj-gold`, `#mj-spark`)
drive the logo entrance animation. If an original vector file ever turns up, replace these SVGs with it.

## Landing page and motion

The home page is one story: night-sky hero → statement → services rail → projects → process → why us → figures →
testimonials → closing section with a three-field quote form. The motion is built without animation libraries:

- **Hero scene** (`HeroScene.vue`, canvas): galaxy, stars, three sweeping lines and a rising tower drawn once, then idling.
  It pauses off-screen, mirrors for English, uses a lighter composition on phones, and shows a still frame for reduced motion.
- **Logo entrance**: plays once per visit on the home page (decided before first paint, so there is no flash).
- **Scroll-linked**: statement word fill, pinned services rail (desktop), process line, gentle parallax.
- **Reveals**: images open along the logo's diagonal; service and advantage icons draw themselves.

Everything is visible without JavaScript and static for people who turn on reduced motion.

## Content management (Django Admin)

Staff manage everything without code changes:

- **Company → Company profile:** name, description, story, mission, vision, quality/safety statements, contacts,
  address, map coordinates, working hours, social links.
- **Company:** values & advantages (icon + text), process steps, statistics, team members, certifications.
- **Services / Projects:** full CRUD with slugs, ordering, featured flags, cover images, gallery inline, SEO overrides,
  and *View on site* links.
- **Testimonials:** shown only when *published* **and** *client approved publication* are ticked.
- **Enquiries:** contact and quote requests with status workflow, internal notes and secure attachment download.
- **Website → Website settings:** hero copy, hero background (animated illustration, photo or video), hero video,
  the logo entrance switch, the home statement, section images, closing CTA, default SEO/sharing image, Search Console
  token, and the **Preview placeholder content** launch switch.
- **Website → Page SEO:** title/description/image overrides for Home, About, Services, Projects and Contact.

### Placeholder workflow (no invented business data)

`seed_content` creates only what the logo states (the company name in both languages) plus **flagged placeholder**
copy. Nothing in it is a real claim: no projects, clients, figures, dates, certifications, testimonials or contact
details. Placeholder items show a yellow **PLACEHOLDER** badge and a filter in the admin, and a dashed *placeholder* marker
on the site while *Preview placeholder content* is on. Statistics flagged as placeholder never display a number.
Before launch:

1. Replace each placeholder item and use the *Mark selected as real* action (or untick the flag).
2. Delete the `[SAMPLE]` projects (`seed_demo_projects --clear`) if they were created.
3. Untick **Website settings → Preview placeholder content.** Any remaining placeholders disappear from the public site.

Placeholder service and project pages are always `noindex` and are excluded from the sitemap, and placeholder copy is never put into
structured data.

---

## Deployment outline (not performed)

- **Backend:** `pip install -r requirements/production.txt`, `DJANGO_SETTINGS_MODULE=config.settings.production`,
  `python manage.py migrate && python manage.py collectstatic`, run `gunicorn config.wsgi` behind a TLS proxy.
  Serve `/media/` from the proxy or a CDN (or use S3). `private_media/` must **not** be web-served.
  `python manage.py check --deploy` passes, except the HSTS preload warning, which is opt-in via env.
- **Frontend:** `npm ci && npm run build`, run `node .output/server/index.mjs` (or any Nitro preset). Set
  `NUXT_PUBLIC_SITE_URL` to the real domain before building so canonical links and the sitemap are correct.
- Use PostgreSQL and Redis in production.
