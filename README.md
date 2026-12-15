# NaIA sandbox

A FastAPI API with a React visor.

<!-- The lines between project:start and project:end are this project's own: introduce it here.
The template never changes them, so `copier update` cannot conflict there ("Template updates"). -->

<!-- project:start -->
Este repositorio es un sandbox donde se prueba cómo NaIA planifica y construye cambios en una API FastAPI con un visor React.
<!-- project:end -->

- **API**: FastAPI on Python 3.14, PostgreSQL through asyncpg with plain SQL migrations, traces in Logfire.
- **Visor**: Vite + React + TypeScript + Tailwind CSS 4, calling the API through a client typed from its OpenAPI schema.
- **Deploy**: the API on Render, the visor on Vercel, the database on Neon.

Working with a coding agent? It reads [AGENTS.md](AGENTS.md), which has the layout, the commands
and the conventions; this README covers the same ground for people.

## Start from scratch

You need [uv](https://docs.astral.sh/uv/), [Node 26](https://nodejs.org) and [Docker](https://docs.docker.com/get-docker/). Then:

```bash
make doctor   # checks the tools and says how to fix what is missing
make setup    # installs everything, starts PostgreSQL on :5437, migrates
make dev      # API on http://localhost:8000/api, visor on http://localhost:5173
```

The API documentation is at http://localhost:8000/docs while `make dev` runs. Nothing needs
credentials locally: Logfire sends nothing without a token, and the database is the local container.
Optional local settings: `backend/.env.example` and `frontend/.env.example`.
Several git worktrees of the project can run `make setup` and `make check` at the same time: they
share one local PostgreSQL. Run `bash scripts/db-name.sh` to see this checkout's development
database. Its disposable database has the same name followed by `-test`. Pytest checks the name
and the database comment before it empties the public schema. For a separately managed test
database ending in `-test` or `_test`, set its PostgreSQL database comment to
`NAIA_SANDBOX_TEST_DATABASE_URL` only after confirming it is disposable.

When updating a project with existing worktrees, `make db-up` moves its own generated URL in
`backend/.env` to the new database name and reports the previous name. Existing databases keep
their data. To carry development data forward, dump the previous database and restore it into
the new development database before running `make setup`. Custom connection URLs are preserved.

## Everyday commands

| Command | What it does |
| --- | --- |
| `make check` | Formatting, lint, types, API contract, tests, build and Playwright: what the CI runs. |
| `make test` | pytest and Vitest; `make e2e` runs Playwright. |
| `make coverage` | The backend lines that no test runs (a report, no threshold). |
| `make fmt` | Formats and auto-fixes the code. |
| `make types` | Regenerates the OpenAPI schema and the visor's API types after an API change. |
| `make migrate` | Applies new migrations (`backend/src/naia_sandbox/db/migrations/`). |
| `make github-setup` | Creates the labels and the queue issue that agents work from (once; needs `gh`). |
| `make help` | Lists every target. |

## Cómo se usa este sandbox

- Para pedir un cambio, descríbelo con tus palabras en NaIA: una sesión lo construye y te lo enseña en un pull request.
- Antes de que se escriba código, pide primero el plan, léelo y apruébalo: el trabajo empieza solo cuando tú das el visto bueno.
- Si la sesión te necesita, te hace una pregunta que aparece como una tarjeta: respóndela y el trabajo continúa.
- Solo tú puedes fusionar un cambio que el revisor no ha aprobado.

## Spike

This section is a test for the NaIA phase 0 checks.

Second line.

## Python in VS Code

After `make setup`, open the repository root as a trusted workspace in VS Code. Install the
recommended extensions and select the Python interpreter in `backend/.venv`. The Astral ty
extension finds the locked executable there and provides Go to Definition, completions and
diagnostics. Ruff formats Python and sorts imports on save.

To reproduce the editor's diagnostics in a terminal:

```bash
cd backend
uv run --locked ty --version
uv run --locked ty check
```

This project requires Pyright in `make check` and the Backend CI check. From `backend/`, run
`uv run --locked pyright` to reproduce it. The separate `ty (informational)` CI job annotates the
pull request with the editor's findings.

When updating from Pylance, run `uv sync` in `backend/`, commit the updated `backend/uv.lock`
and reload the VS Code window. Copier keeps the project's saved `type_checker` answer.

## Deploy

Pushing to `main` deploys; the CI must pass first. These one-time steps connect the services.
None of them is needed to develop locally.

**Database (Neon).** Create a project at https://console.neon.tech in an EU region (Frankfurt,
`aws-eu-central-1`). Copy two connection strings from "Connect": the **direct** one, and the
**pooled** one (host with `-pooler`).

**Logfire.** Logfire is how your coding agent sees production: the API sends a trace of every
request, the visor sends the errors of the browser, and the agent queries them through Logfire's MCP
server instead of guessing ("is the commit I merged live and without errors?", "what failed at
21:40?"). Create a project at https://logfire.pydantic.dev in the **EU** region: the project was
generated for it (`logfire_region` in `.copier-answers.yml`), and a Logfire account stays in the
region where it signed up. If Logfire then offers a prompt to paste to your coding agent, skip
it: this project is already instrumented. What to create there:

- A **write token** (Settings → Write tokens): `LOGFIRE_TOKEN` on the API's platform.
- A **read token** (Settings → Read tokens) for `naia-sandbox obs status`: save it in
  `~/.config/naia-sandbox/logfire-read-token` or export it as `LOGFIRE_READ_TOKEN`.
- A **frontend application** (Frontend → Applications), for browser errors. Set the two values
  it generates in Vercel: its restricted token as `VITE_LOGFIRE_TOKEN` and the region's URL,
  `https://logfire-eu.pydantic.dev`, as `VITE_LOGFIRE_BASE_URL`. The visor sends only the traces that
  had an error, so healthy browser traffic does not show up: `frontend/src/telemetry.ts` says
  which two lines to remove to see it.
- **Access for the agent.** The MCP server is declared in `.mcp.json` (Claude Code) and
  `.codex/config.toml` (Codex). On your computer it signs in through the browser the first time:
  `/mcp` in Claude Code, `codex mcp login logfire` in Codex. A cloud session cannot open a
  browser: it needs an **API key** (Settings → API Keys) with the scope `project:read`, plus
  `project:read_alert` to see issues; [Cloud sessions](#cloud-sessions) says where it goes.

For an account in the other region, run `copier update --defaults --data logfire_region=us`.

**API (Render).** Dashboard → New → Blueprint → this repository. Render reads `render.yaml`
(Docker, Frankfurt, free plan, health check `/api/healthz`) and asks for the secrets: `DATABASE_URL`
(Neon, direct) and `LOGFIRE_TOKEN`. Its URL will be `https://naia-sandbox-api.onrender.com` unless the name
is taken. Migrations run at start-up. The free plan sleeps after 15 idle minutes; the first request then takes about a minute.

**Visor (Vercel).** Import the repository at https://vercel.com/new with root directory
`frontend`. `frontend/vercel.json` proxies `/api` to `https://naia-sandbox-api.onrender.com`: if the API's real URL is
different, change it there. Web Analytics: turn it on in the project (no cookies).

**Origin secret (recommended).** So that nothing reaches the API without going through Vercel,
generate a value (`python3 -c "import secrets; print(secrets.token_urlsafe(32))"`) and set it as
`ORIGIN_SECRET` in the Vercel project (Production and Preview: previews call the same API) and as
`NAIA_SANDBOX_ORIGIN_SECRET` on the API's platform. The API then answers 403 to /api requests that did not
come through the visor's domain (`/api/healthz` excepted), so scripts call `https://<visor>/api/…`.
Without the Vercel variable, Vercel sends the literal text `$ORIGIN_SECRET`: set both or neither.

**GitHub.** Protect `main`: require pull requests and the checks `Backend` and `Frontend`, and
allow auto-merge (Settings → General → "Allow auto-merge"). `make github-setup` creates the labels
and the queue issue of [Handing work to agents](#handing-work-to-agents).

**After a deploy.** Ask your agent whether the commit is live and without errors: it looks in
Logfire (the `look-at-production` skill). From your terminal,
`cd backend && uv run naia-sandbox obs status --commit <sha> --wait 15` says when the commit is live and
lists any error since. While it waits it asks production's own `/api/healthz`, because a
deployment that nobody has called yet has sent no trace. It reads the address from
`PRODUCTION_URL` in `backend/src/naia_sandbox/obs.py`, generated as `https://naia-sandbox-api.onrender.com`: once the API
is deployed, write the real address there if it is another one.

## Handing work to agents

Every agent session starts from zero, so the agreement with all of them is written down:
`AGENTS.md` ("How the work flows", "Issues") says how work is chosen, what an agent decides alone
and records for you, the short list of things it asks first, and when it stops. Your side of it:

1. **Have the work written as issues.** Ask an agent ("write an issue for …"): it uses the
   `write-an-issue` skill. Each issue states its level, which says how much model it needs, and
   "Done when", which is what you will get. Read that part before approving.
2. **Approve.** Add the label `approved` (`gh issue edit <number> --add-label approved`, or on the
   issue's page) and list the issue in the pinned "Queue" issue, in the order you want. Without the
   label an issue is an idea that no session takes; `parked` says not now.
3. **Start a session on the next one.** Open the project with your agent, with a model that
   matches the issue's level, and say "take the next approved issue" or "take issue 12". One
   session per issue. A `demanding` issue starts with "plan issue 12"; the code comes after you
   have read the plan.
4. **Look at the result.** The pull request maps each criterion to its test, lists the
   "Decisions made" for you to disagree with, and ends with "How to see it". A session that could
   not finish says on the issue what it tried and what fails, and labels it `parked`: answer
   there, then take `parked` off for the next session.

Create the labels and the queue issue once per repository, with `gh` signed in:

```bash
make github-setup   # level:light, level:standard, level:demanding, approved, parked, queue, and the pinned "Queue" issue
```

It only creates what is missing, so it is safe to run again. New issues can also be written on
GitHub's page: the "Task" form asks for the same sections the agents write.

### Running the queue while you are away

The template ships no orchestrator and no always-on service: in a one-person project your
attention is the limit, not the number of agents. Two ways to keep the queue moving, both with
the `take-the-next-issue` skill as the whole prompt:

- **A cloud or background session per issue, started by hand.** Start one on this repository
  with the prompt "use the take-the-next-issue skill" (or "take issue 12"). It needs the
  repository, GitHub access that can read issues and open and merge pull requests, and an
  environment where `make setup` and `make check` pass: [Cloud sessions](#cloud-sessions) says how
  one prepares itself. Where `make check` cannot run, tell the session to open the pull request
  and stop instead of merging: merging deploys.
- **A scheduled session.** Your agent's scheduler, or a timer on a machine of yours that starts
  the agent without a terminal, runs the same prompt every few hours, with the levels that
  session may take ("take the next approved issue of level light or standard"). It takes one
  issue per run and ends.

Run one at a time: two sessions that both add a migration or change the API collide on
migration numbers and the generated API files, and every merge is a deploy you want to be able to tell
apart. To stop it, turn the schedule off; or take `approved` off the issues, since a session that
finds nothing approved ends without doing anything; `parked` holds back a single issue. Give
these sessions GitHub access only: no cloud or database credentials. What needs them is on the
"Ask first" list of `AGENTS.md`, and a session that reaches it stops and writes to you on the issue.

### Cloud sessions

An agent can work on this repository from a session that runs in the cloud instead of on your
computer, so you can start a task from a phone and come back to a pull request. In Claude Code
(claude.ai/code) the repository prepares such a session by itself: `.claude/settings.json` has a
`SessionStart` hook that runs `scripts/cloud-setup.sh`, which does nothing on your computer.

| On your computer | In a cloud session |
| --- | --- |
| PostgreSQL 18 in Docker (`docker-compose.yml`) | With no Docker running, the image's own PostgreSQL, started on the same port (5437) with the same user. An older major version: fine for the tests, and production keeps its own. |
| Playwright downloads its Chromium | The Chrome the image ships (`E2E_CHROME_PATH`): Playwright's download hosts are outside the default network allowlist. |
| Your npm | npm is updated to 11, which `frontend/.npmrc` needs. |
| `make setup` by hand | The script runs it and prints one line with the result; the agent fixes what it reports before the task. |
| `gh pr` and `gh issue` | The REST API through `gh api`: the session's GitHub access refuses the other one (`ship-a-change` has the calls). |

Once: connect GitHub to the cloud environment with access to this repository. The default
environment is enough (limited network access, package managers allowed). Never put a database
connection string or a deploy token in the environment: a session does not need them, and any
command it runs could read them. Another tool's cloud environment can run the same script as
its set-up step: `bash scripts/cloud-setup.sh --force`.

To let cloud sessions see production, give the environment a read-only Logfire API key (the
Logfire step of the deploy instructions says which) as a **network secret**, not as a variable:
type Bearer, header `Authorization`, allowed host `logfire-eu.pydantic.dev`. The cloud's proxy adds it
to the requests for that host after they leave the session, so the key itself is never inside it.

## Skills for coding agents

Codex and Claude Code find the same instructions and skills in this project. Codex reads
`AGENTS.md` and `.agents/skills/`; Claude Code reads `CLAUDE.md`, which imports `AGENTS.md`, and
`.claude/skills/`, a link to `.agents/skills/`. Open the project's folder in the Codex app, or run
`codex` or `claude` in it. `make check` fails if one of those files or the link goes missing.

Codex reads the first 32 KiB of `AGENTS.md` unless a setting says otherwise, and cuts a longer
file there. `.codex/config.toml` raises that to 64 KiB (`project_doc_max_bytes`), and `make check`
fails if `AGENTS.md` grows past it. Codex applies that file only in a project you trust: say yes
when it asks.

`.agents/skills/` gives agents the project's own procedures and links to the skills that FastAPI,
Typer and Logfire ship in their packages, so the guidance matches the
installed versions. More skills that fit this project live in other repositories; add the ones you
want with [`npx skills`](https://github.com/vercel-labs/skills) (it needs Node), which records the
commit of each in `skills-lock.json` (commit it). `--min-release-age=7` runs a release of the tool
that is at least 7 days old, as the rest of the project installs:

```bash
npx --min-release-age=7 skills add pydantic/skills --skill pydantic                # Pydantic models and validation
npx --min-release-age=7 skills add pydantic/skills --skill logfire-query           # query this project's traces
npx --min-release-age=7 skills add pydantic/skills --skill logfire-frontend        # browser errors and Web Vitals
npx --min-release-age=7 skills add microsoft/playwright-cli --skill playwright-cli # drive a browser from the agent
npx --min-release-age=7 skills add neondatabase/agent-skills --skill neon-postgres # the production database
npx --min-release-age=7 skills add render-oss/skills --skill render-deploy         # deploys on Render
```

They are read as instructions: look at what a skill says before adding it.

## Commit style

This project uses `commit_style=gitmoji` for commit subjects, PR titles and final squash
subjects. Use one Unicode emoji followed by a space and an English imperative summary,
for example `🐛 Reject expired sessions`. The small category list is in `AGENTS.md`. Keep the summary descriptive by itself.
The `ship-a-change` skill carries the final PR title into the squash commit on `main`.
This convention does not automate versions or changelogs.

To use messages without emojis, run `copier update --defaults --data commit_style=plain` from a
clean worktree; to opt into emojis, use `--data commit_style=gitmoji`. Commit the saved answer in
`.copier-answers.yml` together with the generated instructions. Later updates keep that choice.
Older projects without the answer take `gitmoji`; pass `--data commit_style=plain` on their first
update to preserve plain messages. Existing commits are never rewritten.

## Template updates

This project was generated with [Copier](https://copier.readthedocs.io) from `full-stack-blueprint`.
To take later improvements: commit or stash your work, run `copier update --defaults`, resolve
conflicts, then `make setup && make check`. The template's release notes say what each version
changes (its repository is `_src_path` in `.copier-answers.yml`).

An update rewrites the lines the template improved and keeps your changes around them; it leaves
conflict markers only where both changed the same lines. Who owns what:

| | Files | On an update |
| --- | --- | --- |
| Yours alone | `project.mk` (your make targets and check steps); the lines between `<!-- project:start -->` and `<!-- project:end -->` in `README.md` and `AGENTS.md`; every file you add (routes, migrations, tests, screens, skills) | Never touched, never a conflict. |
| The template's | The rest of `README.md` and `AGENTS.md`, the `Makefile`, `scripts/`, `.github/`, the skills in `.agents/skills/` it shipped and the deploy files | Brought up to date. Put what is yours in the places above instead of editing these: an edit here conflicts when the template changes the same lines. |
| Shared | The code the project grows from (`backend/src/`, `frontend/src/`, the tests) and the dependency lists | Merged. The example route and page are meant to be replaced; raise a dependency's range only when the code needs it. |

Switching between `sessions` and database-backed `oidc` requires a data migration after either
sign-in schema has been applied. Before running setup or deploying, restore previously applied
migration files from Git and remove the newly generated, unapplied sign-in bootstrap. Write a
new forward migration that preserves account IDs and references. Rehearse account mapping,
credential enrollment or revocation, and rollback on a restored copy of the database. See
[Switching sign-in modes with existing accounts](https://github.com/ebotiab/full-stack-blueprint/blob/main/docs/choosing-your-options.md#switching-sign-in-modes-with-existing-accounts).

## Gate check

A line added by the NaIA phase 0 gate check.

A line that starts the queue check.

This line was added by a session launched from NaIA.

This sandbox was used to try NaIA's "Ask for a change" on 10 December 2026.

*Probar hoy, mejorar mañana*

Codex check 9a.

Codex check 9c.
Codex trial 28a.
Written by Codex on 15 December 2026.
