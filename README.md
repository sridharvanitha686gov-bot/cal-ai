# CalAI — LinkedIn AI Content Manager

A complete, local-first LinkedIn content workspace for Windows 11. Write with AI,
edit and approve deliberately, schedule in **Asia/Kolkata (IST)**, publish through
the **official LinkedIn Posts API**, and review honest analytics and history.

> **No demos, no fakes.** Every publish button makes a real LinkedIn API call. If
> credentials are missing the app says so and never claims a post went live.
> Analytics values that LinkedIn does not expose are shown as **unavailable**,
> never as invented zeros.

---

## Contents

1. [What you get](#what-you-get)
2. [Tech stack](#tech-stack)
3. [Project structure](#project-structure)
4. [Windows 11 setup (PowerShell)](#windows-11-setup-powershell)
5. [Configure `.env`](#configure-env)
6. [First run](#first-run)
7. [LinkedIn app + OAuth setup](#linkedin-app--oauth-setup)
8. [AI provider setup](#ai-provider-setup)
9. [Using the app](#using-the-app)
10. [Scheduling and publishing rules](#scheduling-and-publishing-rules)
11. [Analytics: what is and is not available](#analytics-what-is-and-is-not-available)
12. [Security model](#security-model)
13. [Privacy policy (LinkedIn app review)](#privacy-policy-linkedin-app-review)
14. [Hosting](#hosting)
15. [MySQL instead of SQLite](#mysql-instead-of-sqlite)
16. [Tests](#tests)
17. [Troubleshooting](#troubleshooting)
18. [Limitations](#limitations)

---

## What you get

| Area | Details |
| --- | --- |
| **Dashboard** | Stat cards, 8-week activity chart, upcoming schedule, recent activity. |
| **AI generator** | Three distinct versions per request, hooks, hashtags, CTA, audience/tone/language/length controls, save any version as a draft. |
| **Editor** | Rich text, hashtag handling, live character counter (3000 limit), image upload with preview and alt text, real LinkedIn-style preview. |
| **Workflow** | Draft → Pending approval → Approved → Scheduled → Published, with rejection reasons and one-click retry for failures. |
| **Scheduling** | IST picker, persistence across restarts, duplicate-safe APScheduler jobs, publish-now, cancel, retry. |
| **Calendar** | Month view of scheduled, published, failed and draft posts. |
| **Analytics** | Real LinkedIn reactions/comments where exposed; unavailable metrics clearly labelled; no fabricated impressions. |
| **History** | Searchable, filterable, paginated post history and a full activity/AI audit trail. |
| **LinkedIn** | OAuth 2.0 + OpenID Connect with PKCE, encrypted tokens, verify, refresh, disconnect. |
| **Privacy** | Public `/privacy` policy with operator/contact details, linked from the footer and the LinkedIn setup card. |
| **Settings** | AI provider/model/temperature, content defaults, password change, environment health. |
| **UI** | Premium dark/light theme, responsive sidebar, toasts, loading/empty states, confirmation dialogs, Chart.js. |

### Pages

`/` Dashboard · `/generator` AI studio · `/posts/new` Editor · `/drafts` · `/approvals`
· `/scheduled` · `/calendar` · `/published` · `/analytics` · `/linkedin` · `/settings`
· `/activity` · `/ai-history` · `/privacy`

---

## Tech stack

- **Backend:** Python 3.11+ (verified on 3.14), Flask 3, SQLAlchemy 2, Flask-SQLAlchemy,
  Flask-Login, Flask-WTF (CSRF), APScheduler 3, cryptography (Fernet), Pillow, requests.
- **Database:** SQLite by default. MySQL/MariaDB supported through `DATABASE_URL`
  (the schema is portable; JSON columns map to MySQL `JSON`).
- **Frontend:** Bootstrap 5, Bootstrap Icons, Chart.js, custom CSS/JS. No build step.
- **AI:** Google Gemini, any OpenAI-compatible endpoint, or local Ollama — keys are read
  from environment variables only.

---

## Project structure

```text
linked in/
├─ app/
│  ├─ __init__.py            # app factory, auth gate, context, error handlers
│  ├─ constants.py           # statuses, categories, tones, languages, providers
│  ├─ extensions.py          # db, login_manager, csrf
│  ├─ utils.py               # UTC/IST helpers, validation, activity logging
│  ├─ models/
│  │  ├─ user.py             # owner account
│  │  ├─ post.py             # Post + ScheduledJob
│  │  ├─ linkedin_account.py # encrypted OAuth tokens + status helpers
│  │  └─ activity.py         # Activity, Setting, AiGeneration
│  ├─ routes/
│  │  ├─ auth.py             # /setup, /login, /logout (throttled)
│  │  ├─ pages.py            # server-rendered pages
│  │  ├─ api.py              # posts, workflow, scheduling, uploads, calendar
│  │  ├─ ai.py               # /api/ai/* generation + rewrite endpoints
│  │  ├─ linkedin.py         # OAuth connect/callback/disconnect/verify/refresh
│  │  └─ settings.py         # AI settings, test AI, password change
│  ├─ services/
│  │  ├─ ai_service.py       # Gemini / OpenAI-compatible / Ollama REST clients
│  │  ├─ analytics_service.py# metrics sync + aggregations (NULL = unavailable)
│  │  ├─ crypto.py           # Fernet token encryption + redaction
│  │  ├─ images.py           # upload validation + re-encoding
│  │  ├─ linkedin_service.py # OAuth PKCE, userinfo, images, Posts API
│  │  ├─ publish_service.py  # atomic publish claim, no duplicate publishing
│  │  └─ scheduler_service.py# APScheduler jobs + DB reconciliation
│  ├─ templates/             # Jinja pages, macros, auth, errors
│  └─ static/                # app.css, app.js, page-specific JS
├─ instance/                 # SQLite databases (created at runtime)
├─ uploads/                  # re-encoded uploaded images (created at runtime)
├─ tests/                    # pytest suite (33 tests)
├─ config.py                 # env-driven configuration
├─ init_db.py                # optional schema/bootstrap CLI
├─ run.py                    # development server entry point
├─ requirements.txt
├─ pytest.ini
└─ .env.example
```

---

## Windows 11 setup (PowerShell)

Open **PowerShell** and run these commands from the project folder. The folder name
contains a space, so keep the quotes.

```powershell
cd "C:\Users\sridhar\Desktop\linked in"

# 1. Create and activate a virtual environment
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1

# If activation is blocked by the execution policy, allow it for this shell only:
# Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force

# 2. Install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

# 3. Create your environment file
Copy-Item .env.example .env
```

### Generate secure secrets

Run these two commands and paste the output into `.env`:

```powershell
# Strong SECRET_KEY (sessions + CSRF)
python -c "import secrets; print(secrets.token_urlsafe(64))"

# Fernet key used to encrypt LinkedIn tokens at rest
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Open `.env` with `notepad .env` and set:

```dotenv
SECRET_KEY=<the long random string>
TOKEN_ENCRYPTION_KEY=<the Fernet key>
```

> Keep `.env` private. Never commit it, paste it into a chat, or put API keys in
> frontend code. Changing `SECRET_KEY` after connecting LinkedIn invalidates the
> derived fallback key; set an explicit `TOKEN_ENCRYPTION_KEY` to avoid that.

---

## Configure `.env`

`.env.example` documents every option. The important ones:

| Variable | Purpose |
| --- | --- |
| `SECRET_KEY` | Flask session/CSRF signing key. **Change it.** |
| `TOKEN_ENCRYPTION_KEY` | Fernet key for stored OAuth tokens. Recommended. |
| `AUTO_LOGIN` | `1` (default) opens the app directly as one local owner; `0` restores the legacy `/setup` + `/login` flow. |
| `DATABASE_URL` | `sqlite:///calai.db` by default (resolved inside `instance/`). |
| `SESSION_COOKIE_SECURE` | `0` for `http://127.0.0.1`; use `1` behind HTTPS. |
| `SCHEDULER_ENABLED` | `1` to publish scheduled posts automatically. |
| `SCHEDULER_TIMEZONE` | `Asia/Kolkata` (IST) by default. |
| `LINKEDIN_CLIENT_ID` / `LINKEDIN_CLIENT_SECRET` | From your LinkedIn developer app. |
| `LINKEDIN_REDIRECT_URI` | Must exactly match the app's authorised redirect URL. |
| `LINKEDIN_API_VERSION` | Versioned API header, e.g. `202506`. Update if LinkedIn rejects it. |
| `AI_PROVIDER` | `gemini`, `openai` or `ollama`. |
| `GEMINI_API_KEY`, `OPENAI_API_KEY`, `OLLAMA_BASE_URL` | Provider credentials/endpoints. |
| `AI_REQUEST_TIMEOUT` | Seconds before an AI request times out (default 90). |
| `MAX_UPLOAD_MB` | Image upload limit (default 8 MB). |
| `PORT` | Development server port (default 5000). |

---

## First run (no sign-in)

The database tables are created automatically on startup. You can optionally run the
bootstrap script first:

```powershell
# Optional: create the schema and personalise the local owner
python init_db.py

# Optional: set the local owner's display identity (useful if you re-enable login)
python init_db.py --email you@example.com --name "Your Name" --password "a-strong-password" --force-password

# Start the app
python run.py
```

Open **<http://127.0.0.1:5000>**.

- The app opens **directly on the dashboard** — there is no login or setup screen.
- A single local owner (`owner@localhost`, "Workspace Owner") is created automatically
  and is used for all drafts and activity. You can personalise it with `init_db.py`.
- `/login` and `/setup` redirect to the dashboard. Set `AUTO_LOGIN=0` in `.env` only if
  you deliberately want to restore the legacy sign-in flow.
- The server binds to `127.0.0.1` only and the reloader is disabled so only **one**
  APScheduler instance runs. Keep this terminal open while the scheduler should work.

---

## LinkedIn app + OAuth setup

CalAI uses only official LinkedIn endpoints — no browser automation, Selenium or
password sharing.

1. Go to <https://www.linkedin.com/developers/apps> and **Create app**.
   LinkedIn requires the app to be associated with a LinkedIn Page you administer.
2. In the app's **Products** tab, request:
   - **Sign In with LinkedIn using OpenID Connect** → `openid`, `profile`, `email`
   - **Share on LinkedIn** → `w_member_social`
3. In the **Auth** tab, add this exact redirect URL:
   ```text
   http://127.0.0.1:5000/linkedin/callback
   ```
4. Copy the **Client ID** and **Client Secret** into `.env`:
   ```dotenv
   LINKEDIN_CLIENT_ID=...
   LINKEDIN_CLIENT_SECRET=...
   LINKEDIN_REDIRECT_URI=http://127.0.0.1:5000/linkedin/callback
   LINKEDIN_SCOPES=openid profile email w_member_social
   ```
5. Restart `python run.py`, open **LinkedIn Account** in the app, and click
   **Connect LinkedIn**. The app uses the authorization-code flow with **PKCE S256**
   and a one-time `state` value, then reads your member `sub` from `/v2/userinfo`
   and stores `urn:li:person:<sub>`.
6. Tokens are encrypted with Fernet before being written to the database. Use
   **Verify connection** and **Refresh token** on the LinkedIn page when needed.
   **Disconnect** deletes local tokens and cancels pending schedules.

If any credential is missing, the LinkedIn page shows exactly what is missing and
publishing remains disabled. The app never pretends a publish succeeded.

### How publishing works

- **Image posts:** `POST /rest/images?action=initializeUpload` → upload the binary
  to the returned URL → create a post referencing `urn:li:image:<id>`.
- **Text posts:** `POST /rest/posts` with `author`, `commentary`, `visibility`,
  `distribution` and `lifecycleState`.
- The API version is sent in the `LinkedIn-Version` header. LinkedIn retires versions
  regularly; if you see a version error, bump `LINKEDIN_API_VERSION` to a supported
  `YYYYMM` value and restart.

---

## AI provider setup

Choose one provider in **Settings → AI provider**. API keys live only in `.env`.

### Google Gemini (default)

1. Create a key at <https://aistudio.google.com/app/apikey>.
2. Set in `.env`:
   ```dotenv
   AI_PROVIDER=gemini
   GEMINI_API_KEY=...
   GEMINI_MODEL=gemini-2.0-flash
   ```

### OpenAI-compatible (OpenAI, Groq, OpenRouter, LM Studio, vLLM…)

```dotenv
AI_PROVIDER=openai
OPENAI_API_KEY=...
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

Point `OPENAI_BASE_URL` at any compatible gateway (for example Groq, OpenRouter,
LM Studio or a local vLLM server) and set the matching model name.

### Local Ollama

```powershell
ollama pull llama3.1
ollama serve
```

```dotenv
AI_PROVIDER=ollama
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=llama3.1
```

Then open **Settings** and click **Test AI connection**. The test performs a real
request and reports the provider/model it reached. A failed test is shown as a
failure — it is not a fake “connected” banner.

---

## Using the app

1. **Generate** — pick a category, topic, audience, tone, language and length.
   The generator returns **three distinct versions** with hooks and hashtags.
   Regenerate or save any version as a draft.
2. **Edit** — adjust the copy, add hashtags, upload a PNG/JPG/WEBP image (validated,
   re-encoded to strip metadata), add alt text, and watch the live 3000-character
   counter. The preview mirrors the LinkedIn feed card.
3. **Submit for approval** — moves the post to the approval queue.
4. **Approve or reject** — only approved posts can be scheduled or published.
   Rejections require/record a reason and return the post to drafts.
5. **Schedule or publish now** — choose an IST date/time, or publish immediately.
6. **Track** — use Scheduled, Calendar, Published, Analytics and Activity to follow
   the lifecycle. Every AI request is recorded in AI History.

### Editing resets approval (by design)

If you edit an approved or scheduled post, the app cancels any pending schedule and
returns the post to **Draft**. You must approve it again. This prevents unreviewed
content from being published.

---

## Scheduling and publishing rules

- Scheduling requires a connected LinkedIn account and an approved (or failed) post.
- Times are chosen in **IST** and stored as naive UTC; the browser renders them in IST.
- The scheduler keeps jobs in APScheduler's SQLite job store **and** in the
  `scheduled_jobs` table. On restart, pending schedules are reconciled instead of
  silently disappearing.
- A post is claimed atomically (`status = publishing`) before any network call, so the
  scheduler and a manual “publish now” can never publish the same post twice.
- Rescheduling cancels the previous pending job.
- Failures are stored with a redacted error message. Use **Retry** to try again.
- Disconnecting LinkedIn cancels pending schedules and returns those posts to
  **Approved**.
- If `SCHEDULER_ENABLED=0` or the scheduler is unavailable, the UI warns that the post
  will not publish automatically. Approve/publish-now still works while the server runs.

---

## Analytics: what is and is not available

LinkedIn's public API does **not** expose impressions, reach, reposts or engagement
rate for personal member posts. CalAI therefore:

- stores `NULL` for unavailable metrics and labels them **unavailable**;
- attempts the documented `GET /v2/socialActions/{urn}` endpoint for reactions and
  comments only, and stores those when LinkedIn returns them;
- keeps previous values if LinkedIn is temporarily unavailable instead of zeroing them;
- never calculates an engagement rate without a real impressions count;
- never fabricates charts, totals or “last 30 days” numbers.

If the app shows “unavailable”, that is the truthful state for member posts — not a bug.

---

## Security model

- Separate `.env` file; secrets are never rendered to the browser.
- CSRF protection on every state-changing request (`X-CSRFToken` header for JSON).
- Session cookies: `HttpOnly`, `SameSite=Lax`, optional `Secure`.
- Login throttling (7 attempts / 15 minutes per IP) and PBKDF2 password hashing.
- OAuth `state` validation and PKCE `S256` code challenge.
- LinkedIn access/refresh tokens encrypted at rest with Fernet; decrypted only when
  needed for an API call. Tokens are never logged or returned by any endpoint.
- Error messages and logs pass through a redactor.
- Uploads: extension allow-list, Pillow decoding, pixel-bomb guard, dimension limit,
  random filenames, re-encoding, and serving only through an authenticated route.
- Single-owner app. With `AUTO_LOGIN=1` (the local default) every request runs as the
  one local owner so there is no sign-in screen. With `AUTO_LOGIN=0` every page and API
  is gated by Flask-Login: anonymous API calls return `401`, page requests redirect to
  `/login`.
- Security headers: `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`,
  `Permissions-Policy`, `Content-Security-Policy`, and `Cache-Control: no-store` on
  API/editor responses.

For production, terminate TLS in front of the app, set `SESSION_COOKIE_SECURE=1`,
serve with a production WSGI server, and keep `run.py`'s single-process scheduler in
mind (do not start multiple worker processes that each run APScheduler).

---

## Privacy policy (LinkedIn app review)

The app publishes a complete privacy policy at **`/privacy`**. It is public (no
sign-in), printable, and covers what data is processed, the LinkedIn and AI
sub-processors, retention, security, cookies, your rights and how to request deletion.
It is linked from the app footer and from **LinkedIn Account → LinkedIn app setup**,
which also shows the exact URL to paste into LinkedIn.

LinkedIn requires a **publicly reachable `https://` URL** before it will approve
production access to the Posts API:

1. Set the operator details in `.env` (see `.env.example`):
   ```dotenv
   PRIVACY_OPERATOR_NAME=Your name or company
   PRIVACY_CONTACT_EMAIL=you@example.com
   PRIVACY_JURISDICTION=India
   PRIVACY_LAST_UPDATED=
   ```
   `PRIVACY_CONTACT_EMAIL` is required for review — the page shows a fallback
   message instead of a contact link when it is empty.
2. Deploy over HTTPS (see [Hosting](#hosting)).
3. In your LinkedIn app, open **Settings → Privacy policy URL** and enter
   `https://your-domain.example/privacy`.
4. Use the same domain for the redirect URI (`https://your-domain.example/linkedin/callback`).

> This page is a good-faith policy for a single-owner, self-hosted app; it is not
> legal advice. If you process data commercially or in the EU/UK, have a lawyer
> review it and add your registered business details.

---

## Hosting

The app is a single-process Flask app with an in-process APScheduler. That is the
one constraint that drives everything else: **run exactly one worker process**, or
scheduled posts may publish twice or not at all.

### Checklist before exposing it

| Setting | Public deployment |
| --- | --- |
| `SECRET_KEY` | Random, 32+ characters. The app refuses to start in production otherwise. |
| `TOKEN_ENCRYPTION_KEY` | Generate once and keep it stable — rotating it invalidates stored LinkedIn tokens. |
| `AUTO_LOGIN` | **Set to `0`** and create an owner password via `/setup` if anyone else can reach the URL. With `AUTO_LOGIN=1`, every visitor has full publish access to your LinkedIn account. |
| `SESSION_COOKIE_SECURE` | `1` (HTTPS only). |
| `PREFERRED_URL_SCHEME` | `https`. |
| `TRUST_PROXY` | `1` **only** behind a reverse proxy you control (Caddy/Nginx/IIS), so client IPs and `https` are forwarded. |
| `TRUSTED_HOSTS` | Your public hostname, e.g. `calai.example.com`. |
| `HOST` / `PORT` | `127.0.0.1:5000` behind a proxy; `0.0.0.0:5000` inside a container. |
| `LINKEDIN_REDIRECT_URI` | `https://your-domain.example/linkedin/callback` — must match LinkedIn exactly. |
| `DATABASE_URL` | SQLite is fine for one owner. On managed hosts, use MySQL. |
| Persistence | Keep `instance/` (SQLite DB + scheduler job store) and `uploads/` on a persistent volume and back them up. |

Run the production server with `python serve.py` (Waitress) or point any WSGI server
at `wsgi:app`. Never expose `python run.py` — it is the development server.

### Option A — small VPS with Caddy (recommended)

A 1 vCPU / 1 GB Linux VPS is enough. Install Python 3.11+, copy the project, then:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then edit it
python serve.py               # listens on 127.0.0.1:5000
```

Put Caddy in front so you get automatic HTTPS:

```caddyfile
calai.example.com {
    reverse_proxy 127.0.0.1:5000
}
```

Then set `TRUST_PROXY=1`, `PREFERRED_URL_SCHEME=https`, `TRUSTED_HOSTS=calai.example.com`
and restart. Run `serve.py` under a process supervisor (systemd, NSSM on Windows, or
`start /b`) so it starts on boot. Keep it to **one** process.

### Option B — Docker

A `Dockerfile` is included. It runs Waitress as a non-root user and persists data on
volumes:

```bash
docker build -t calai .
docker run -d --name calai --restart unless-stopped \
  -p 127.0.0.1:5000:5000 \
  --env-file .env \
  -e HOST=0.0.0.0 \
  -v calai-data:/app/instance \
  -v calai-uploads:/app/uploads \
  calai
```

Keep the Caddy (or Nginx/IIS) reverse proxy in front for TLS, exactly as in Option A.
Do **not** scale the container to multiple replicas.

### Health check and monitoring

`GET /health` is public and returns `{"ok": true, "app": "CalAI", ...}` — use it for
uptime monitors and load-balancer checks. Uptime matters: nothing publishes while the
process is stopped.

### Backups

Back up `instance/calai.db` and `instance/scheduler.sqlite` (or your MySQL database)
together, plus `uploads/`. Without `TOKEN_ENCRYPTION_KEY` a backup cannot decrypt the
stored LinkedIn tokens, so keep the key with your secrets.

---

## MySQL instead of SQLite

Create a database and user, install the included `PyMySQL` driver (already in
`requirements.txt`), then set:

```dotenv
DATABASE_URL=mysql+pymysql://user:password@127.0.0.1:3306/calai?charset=utf8mb4
```

`init_db.py` and app startup create the tables automatically. Keep the scheduler job
store on SQLite (default) or point `SCHEDULER_JOBSTORE_URL` at a supported SQLAlchemy
URL.

---

## Tests

The suite uses an in-memory SQLite database and **mocks all LinkedIn/AI network calls**.

```powershell
.\.venv\Scripts\Activate.ps1
python -m pytest -q
```

Covered behaviour includes:

- authentication gate (pages redirect, API returns 401) and first-run setup;
- every page rendering for the signed-in owner;
- create → submit → approve and reject flows;
- editing approved/scheduled posts resetting approval and cancelling schedules;
- scheduling requires LinkedIn, rescheduling cancels the old job, past times rejected;
- publish-now requires approval and a connection;
- duplicate-publish protection at the service layer;
- failed publishes store a redacted error and can be retried;
- unavailable metrics remain `NULL` (never zero-filled), and available reactions/
  comments are stored without inventing impressions or engagement rate;
- AI generation records history, saves a chosen version as a draft, and provider
  failures are recorded rather than shown as successes;
- the public `/privacy` policy renders without sign-in and security headers are sent.

Current result: **35 passed**.

---

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| `Activate.ps1 cannot be loaded` | Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force` in that shell. |
| Redirected to `/setup` repeatedly | Ensure the database file is writable; run `python init_db.py` and check the printed database path. |
| “LinkedIn app credentials are missing” | Add `LINKEDIN_CLIENT_ID` and `LINKEDIN_CLIENT_SECRET` to `.env` and restart. |
| OAuth returns `redirect_uri` mismatch | The URL in `.env` must exactly match the Auth tab, including `http://127.0.0.1:5000/linkedin/callback`. |
| OAuth returns state/verifier error | Start the connection again from the LinkedIn page; the state is one-time and session-bound. |
| Publish returns 403 / permission error | The app was not granted `w_member_social`; add **Share on LinkedIn**, reconnect, and re-approve the app if needed. |
| Publish returns API version error | Update `LINKEDIN_API_VERSION` to a supported `YYYYMM` value and restart. |
| Scheduled post never fires | Keep `python run.py` running and `SCHEDULER_ENABLED=1`; check the Scheduled page warning and server logs. |
| AI test fails | Confirm the selected provider's key/URL/model in `.env`, restart, and check network access. |
| Impressions show “unavailable” | This is expected for personal member posts; LinkedIn does not expose them. |
| Upload rejected | Use PNG/JPG/JPEG/WEBP under the size limit; files are decoded and re-encoded. |
| `/privacy` shows no contact link | Set `PRIVACY_CONTACT_EMAIL` in `.env` and restart; LinkedIn review needs a reachable contact. |
| Production exits with “Refusing to start” | Set a random `SECRET_KEY` of 32+ characters (not the placeholder) in `.env`. |
| Port already in use | Set `PORT=5001` in `.env` (and update the LinkedIn redirect URL accordingly). |

Logs go to the terminal. Tokens and secrets are redacted; do not paste `.env` contents
into issues or chat.

---

## Limitations

- **Personal profiles only.** Publishing targets the connected member's own profile.
  Company-page posting would require additional LinkedIn products and permissions.
- **No impressions/engagement rate for member posts** — LinkedIn does not expose them
  publicly. The app refuses to invent them.
- **Local single-owner app.** There is no multi-user team, roles or cloud deployment
  configuration. Run it on your own machine and keep it behind a trusted network.
- **Scheduler requires the process to run.** Jobs are persisted and restored on
  restart, but nothing publishes while the app is stopped. If a scheduled time passed
  while the app was down, the job is reconciled and will publish shortly after restart
  (never twice).
- **LinkedIn API versions change.** If LinkedIn retires `LINKEDIN_API_VERSION`, update
  the value and restart.
- **Ollama quality/latency** depends on the local model; the app does not silently
  fall back to another provider.

---

Built for deliberate, honest LinkedIn publishing: AI assists, you approve, the official
API publishes, and the analytics tell the truth.
