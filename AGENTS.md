# NaIA sandbox

A FastAPI API with a React visor.

This file is the instructions for coding agents (Claude Code reads it through `CLAUDE.md`; Codex,
Cursor and others read it directly). People start with the [README](README.md). The project was
generated from the Copier template `full-stack-blueprint`; `.copier-answers.yml` records the
answers and is only changed by `copier update` (see "Template updates").

## This project

What is specific to this project goes between the two markers below: what it is for, its own
layout, commands and conventions, and the lessons one session leaves for the next. Where that
text and the rest of this file disagree, it wins. The template never changes the lines between
the markers, so `copier update` cannot conflict there; the rest of the file is the template's,
and an update rewrites what the template improved ("Template updates").

<!-- project:start -->
This repository is NaIA's sandbox: a place to try, with real sessions, what NaIA does for its
owner. Nothing here is a product.

**Rules of this project.**

- `main` requires the status `Review` (`.github/workflows/review-gate.yml`; NaIA's
  `docs/review-gate/README.md` explains it): right after opening a pull request, and after
  every push to it, follow the `get-it-reviewed` skill. The task is not done while `Review` is
  pending or failing.
- Never set `Review` or `Design`, never edit, delete or resolve the reviewer's comments, never
  write `@codex` followed by anything but `review`, and never write a `naia:pass` or a
  `naia:answer`: those are the owner's, written by NaIA.
- The reviewer is never the writer, and who wrote a pull request is the app GitHub recorded it
  as opened through, never its branch's name. A Codex task does not ask Codex to review its own
  pull request: it waits for Claude's verdict (`get-it-reviewed`). A `naia:verdict` comment is
  written only by the Claude session that follows the `review-a-change` skill, only on a pull
  request opened through `chatgpt-codex-connector`, and that session runs no code of the pull
  request and changes nothing else. It reads that skill from this repository's `main`, never
  from the change.
- To ask the owner anything, use the `ask-the-owner` skill.
<!-- project:end -->

## Where things are

- `backend/`: the API. Python 3.14 (`.python-version`) with uv, FastAPI, asyncpg (no ORM), pydantic-settings, Typer, Logfire.
  - `src/naia_sandbox/api/`: the app (`main.py`) and its routes (`routes.py`). Every route is under `/api`.
  - `src/naia_sandbox/db/`: the connection pool (`pool.py`), the migration runner (`migrate.py`) and the SQL migrations (`migrations/NNNN_name.sql`).
  - `src/naia_sandbox/settings.py`: configuration from environment variables prefixed `NAIA_SANDBOX_`; defaults work locally.
  - `src/naia_sandbox/observability.py`: Logfire set-up and the deployed commit. `obs.py`: production status from traces, and production's address (`PRODUCTION_URL`).
  - `src/naia_sandbox/cli.py`: the `naia-sandbox` command (`migrate`, `openapi`, `obs status`).
  - `openapi.json`: the API contract, generated (`make types`). Committed.
  - `tests/`: pytest; the integration tests use a real PostgreSQL database.
- `frontend/`: the visor. Vite, React, TypeScript, Tailwind CSS 4 (Vite plugin, theme in `src/index.css`), oxlint (with type-aware rules), oxfmt, Vitest, Playwright.
  - `src/api/client.ts`: the typed API client (`openapi-fetch`). `src/api/schema.d.ts` is generated from `backend/openapi.json`: never edit it.
  - `src/text.ts`: what the visor says (loading and error messages) and `LOCALE`, which formats dates (`interface_language`: `en`). A new user-facing string goes there, and the browser tests find elements by it (`text.signIn`), never by a copy of the words.
  - `src/**/*.test.ts`: unit tests (Vitest). `e2e/`: browser tests (Playwright). Every spec imports `test`, `expect` and `mockApi` from `./api.ts`, with the extension (`tsc -b` rejects `./api`). `mockApi(page, { 'GET /api/things': { json: [...] } })` answers `/api` itself, one line per route, and `api.sent('POST /api/things')` returns what the visor sent. Answering a request yourself with `page.route`, match on the URL's path (`(url) => url.pathname.startsWith('/api/')`): a `**/api/**` glob also catches Vite's `/src/api/…` modules, the page never loads, and that `test` fails saying so.
- `Makefile`: one target per task (below); `project.mk`, which it includes, holds the targets and check steps the project adds. `scripts/`: what the Makefile runs (`doctor.sh`, `steps.sh`, `check-skills.sh`, `check-file-names.sh`, `db-name.sh`, `github-setup.sh`) and `cloud-setup.sh`, which prepares a cloud session; `.claude/settings.json` holds the `SessionStart` hook that runs it, and it does nothing on a laptop.
- `docker-compose.yml`: the local PostgreSQL 18 on port 5437, one Compose project (`naia-sandbox`) shared by every checkout of the repository.
- `.github/workflows/ci.yml`: the CI; `.github/scripts/what-changed.sh` decides which half a pull request can affect. `make check` audits the workflows with zizmor: keep `persist-credentials: false` on checkouts and pinned actions. Pyright gates the Backend job. The separate `ty (informational)` job annotates the pull request with editor diagnostics. `.github/dependabot.yml`: weekly grouped dependency updates. `.github/ISSUE_TEMPLATE/task.yml`: the issue form, with the sections of "Issues" below.
- `render.yaml`: the Render Blueprint of the API. `backend/Dockerfile`: its image.
- `frontend/vercel.json`: the visor on Vercel; it proxies `/api` to the API, so there is no CORS.
  `x-vercel-enable-rewrite-caching: 0` keeps Vercel's CDN from caching what the proxy returns.
  Its `routes` rule adds `x-origin-secret` (Vercel variable ORIGIN_SECRET) to every proxied request;
  with `NAIA_SANDBOX_ORIGIN_SECRET` set to the same value, the API answers 403 to /api requests that skip
  Vercel (`api/main.py`, `only_through_vercel`). Scripts then call the API at the visor's domain.
- `.mcp.json` and `.codex/config.toml`: Logfire's MCP server (EU region), declared for Claude Code and for Codex. It is how you see production ("Seeing production" below). `.codex/config.toml` also sets how much of this file Codex reads (`project_doc_max_bytes`, 64 KiB); `make check` fails if the file grows past it.
- `.agents/skills/`: skills for agents (`.claude/skills` links here). The project's own procedures
  (`change-the-api`, `ship-a-change`, `write-an-issue`, `take-the-next-issue`,
  `look-at-production`) are directories; `fastapi`, `typer` and
  `logfire-instrumentation` are links to the skills those libraries ship in `backend/.venv`, so they
  follow the installed version (`make setup` creates their targets, `make check` checks them). Never
  edit a linked skill. `.vscode/`: ty uses the locked `backend/.venv` for Python language services. Ruff formats on save.

## Commands

Run everything from the repository root. No target asks for input; each ends with a reliable exit
code, and the multi-step ones print a summary of what passed and failed. A target the project
adds goes in `project.mk`, never in the `Makefile`; `make help` lists those too.

| Command | What it does |
| --- | --- |
| `make doctor` | Checks uv, Node and Docker (or, without Docker, a PostgreSQL on the project's port); says how to fix what is missing. |
| `make setup` | Installs dependencies, starts PostgreSQL, migrates and generates the API schema and types. Safe to repeat. |
| `make github-setup` | Creates the labels and the pinned queue issue of "How the work flows" on GitHub. Needs `gh` signed in; changes nothing that exists. Not part of `make setup`. |
| `make dev` | Runs the API on :8000 and the visor on :5173 with reload. |
| `make check` | Everything the CI checks. Must pass before a pull request. |
| `make test` | pytest and Vitest. `make e2e` runs Playwright. |
| `make coverage` | pytest with the backend lines no test runs. A report to read, with no threshold to pass. |
| `make fmt` | Formats and auto-fixes (ruff, oxfmt). |
| `make types` | Regenerates `backend/openapi.json` and `frontend/src/api/schema.d.ts`. Run it after any API change. |
| `make migrate` | Applies pending migrations to the local database. |

Single checks while working: `cd backend && uv run pytest tests/test_api.py -k healthz`, `cd frontend && npx playwright test e2e/home.spec.ts`.

## How the work flows

Each task runs in a new session that knows nothing of earlier ones, so what was agreed lives
here, in a skill or on the issue. The owner is the person who directs the project; in a session
they started, they are the user.

- **The queue.** The label `approved` means the owner approved the issue: take it without asking.
  An issue without it is an idea, not a task. The open issue labelled `queue`, pinned, lists the
  approved issues in the order to take them; `parked` means not now, or that a session stopped on
  it and the owner has to look. A `demanding` issue is never taken from the queue: the owner reviews its plan first. A task the owner gives in the session
  needs no label, and everything below applies to it too. The `take-the-next-issue` skill picks
  from the queue; `make github-setup` creates the labels and the queue issue.
- **One at a time where branches collide.** Migration numbers and the generated API files
  (`backend/openapi.json`, `frontend/src/api/schema.d.ts`) collide between branches: at most one task in
  progress adds a migration or changes the API. Before starting one, look at the open pull requests
  (`gh pr list`); if one of them does, take a different task. Other tasks run beside it in their
  own worktrees. When `main` moved under your branch, merge it, give your migration the next free
  number (your development database applied it under the old one: drop that database, "Git
  worktrees" below, and run `make setup`) and run `make types`.
- **Decide; do not ask.** The implementation, names, the layout within the conventions below,
  tests, migrations that only add and merging on green are yours to decide. Record each choice the
  owner might have made differently under "Decisions made" in the pull request, so that they can
  disagree afterwards.
- **Ask first.** Only these, before doing them: a migration that drops or rewrites data; a new
  cloud service or anything that costs money; exempting a dependency from the 7-day rule; a change
  to sign-in or to who can read or change whose data; sending data somewhere it did not go before;
  a doubt about the purpose of the task that would be expensive to undo. Ask on the issue, and in
  the session when the owner is there.
- **Done is the criteria, not an impression.** The issue's "Done when" defines done. Write the
  test of a rule before its code, map each criterion to its test in the pull request, and never
  weaken a test or a criterion to reach green: if a criterion is wrong, say so on the issue and
  stop.
- **Stay inside the issue.** Anything else you notice becomes a new issue (`write-an-issue`),
  without `approved`.
- **When to stop.** After three real attempts at the same failing check (three different fixes,
  not reruns), when the task turns out harder than its level, or when it needs something from "Ask
  first" and the owner is not in the session: push the branch, write on the issue what was tried
  and what fails, label it `parked` so that no other session retakes it, and end the session. An
  unfinished branch with that note is a good result.
- **A second pair of eyes.** Before merging a risky change (a migration, sign-in, anything
  `demanding`), have it reviewed by an agent that did not write it: a new session or a subagent
  that gets the issue and the diff, nothing else. Fix what it finds or answer it in the pull
  request.
- **Show the owner.** The pull request ends with "How to see it": the screen and the steps, in a
  few lines. `ship-a-change` lists the sections of the description.
- **Leave what the next session needs.** A lesson that cost time goes into "This project" at the
  top of this file, or into a skill of the project's own, in the same pull request: what the next
  session could not find out alone, not a diary.

## Cloud sessions

A session can run in a cloud container instead of on the owner's computer (Claude Code from
claude.ai/code, or another tool's cloud environment). `scripts/cloud-setup.sh` prepares it and
prints one line with the result: the `SessionStart` hook in `.claude/settings.json` runs it in a
Claude Code cloud session, and another tool's environment runs `bash scripts/cloud-setup.sh
--force` as its set-up step. What changes for you there:

- If that line says "NOT fully ready", fix it first (it names the log) and include the fix to
  `scripts/cloud-setup.sh` in your pull request: the next session should not hit it again.
- Docker may not be running. PostgreSQL then already answers on port 5437 and `make` uses it;
  it is the image's version, an older major than production's, which is fine for the tests.
- The browser tests use the image's Chrome (`E2E_CHROME_PATH`): Playwright cannot download its own.
- `gh pr …` and `gh issue …` are refused (the session's GitHub access does not include the API
  they use). The REST API through `gh api` does the same: `ship-a-change`, "In a cloud session",
  has the form of each command.
- Nothing else changes: `make check` must pass, "How the work flows" applies as it is (merge on
  green, "Ask first", "When to stop"), and the session has no credentials other than GitHub's
  and, if the owner gave it one, a read-only Logfire key for the MCP server.

## Issues

Work is described in GitHub issues written for agents: the session that takes one has seen none
of the conversation that produced it. Use the `write-an-issue` skill for every new issue; the
issue form on GitHub (`.github/ISSUE_TEMPLATE/task.yml`) asks a person for the same sections.

**Issues say when they are done.** Next to why, what to do and the rules to keep, an issue has
"Done when": observable behaviours, each checkable by a test or by a look of a few seconds that
the criterion itself describes. "Out of scope" names what a reader might expect and is not part of
it. A wide issue lists "Parts": one pull request per part, and the last one closes the issue. The
criteria are written with the issue, before any code: the session that implements is not the one
that defines done.

Every issue opens with its **level** and a few words of why (`standard: a new
route and its screen, both covered by the skills`) and carries the matching label
(`level:standard`). The level says how much model the task needs, so that the most capable one is spent where it matters and
lighter ones do what they can. Whoever creates the issue chooses it, usually an agent that has
just explored the code, which is the cheapest moment to judge it.

| Level | What it is | Model and effort |
| --- | --- | --- |
| `light` | A small, well-specified change that follows an existing pattern in one area. | A mid-tier model at medium effort. |
| `standard` | A feature across the API and a screen that the skills cover, or logic with real edge cases (dates, recurrences, parsing). | A high-tier model at medium effort; high effort when the issue says so. |
| `demanding` | A decision that is expensive to get wrong: security and privacy, the data model of something new, a cross-cutting change, anything that acts for the user. | The most capable model, or the high tier at high effort, with the plan reviewed by the project's owner before any code. |

The table names tiers, not models: model names age within months and each tool (Claude Code,
Codex…) has its own. Issues and labels only ever carry the level; if the project wants the
current model names written down, "This project" is the one place for them.

The exit is the same at every level, `make check` and the `ship-a-change` skill: the checks, the
typed contract and the skills carry much of the judgement, which is what makes a lighter model
safe. Take an issue only when your model and effort cover its level. If it turns out harder than
its level, stop and say so on the issue instead of pushing through.

## Before opening a pull request

1. `make fmt`, then `make check`. All steps must pass; the CI runs the same targets
   (`make check-backend`, `make check-frontend`).
2. If the API changed: `make types` and commit the regenerated files. The CI fails when they are stale.
3. Commit lockfiles (`backend/uv.lock`, `frontend/package-lock.json`) whenever dependencies change.

## Conventions

- **Small pull requests.** One task per branch and per pull request, against `main`. The
  description has the sections `ship-a-change` lists: what changes and why, "Done when",
  "Decisions made", what deserves attention in review and "How to see it".
  Commit subjects, PR titles and final squash subjects follow "Commit style" below.
- **Merge on green.** When the pull request is complete (final description, nothing left to
  decide), mark it with `gh pr merge --squash --auto`: GitHub merges it as soon as the required
  checks `Backend` and `Frontend` pass, and never if they fail. If the CI fails, fix and push; the
  mark stays. If the checks already passed, `--auto` refuses ("clean status"): merge with
  `gh pr merge --squash`. In every case, pass `--subject "$pr_title"` with the final PR title
  as described in `ship-a-change`. This holds only while `main` requires those checks (README, "Deploy"): the
  `ship-a-change` skill looks before marking and, on an unprotected `main`, waits for the CI itself.
- **Merging is deploying.** A push to `main` deploys the API (Render waits for the CI) and the visor (Vercel). Nothing is deployed by hand.
- **Seeing production.** Logfire is your window into production: the API sends a trace of every
  request and the visor the errors of the browser, and you query them through Logfire's MCP server
  with the `look-at-production` skill. Look before you theorize about a failure, and again after
  the fix. Reading only, and nothing from the traces goes into the repository, a pull request or
  an issue.
- **Check production after merging.** A task that touches `backend/` ends when production runs the
  new commit without errors: ask Logfire (`look-at-production`, its first question). Without the
  MCP server, `cd backend && uv run naia-sandbox obs status --commit <merge commit> --wait 15` answers
  the same from a machine with the read token (exit 0: deployed, no errors; 1: errors since the
  deploy; 2: the commit did not show up in time, and the message says where to look; 3: no read
  token). With neither, say that production was not checked. Investigate any error before
  calling the task done. Do not poll production with `curl` meanwhile: one request to
  `/api/healthz` is right only when Logfire shows nothing from the new commit (a deployment
  nobody has called yet sends no trace; `look-at-production`, first question), and `obs status`
  makes it itself.
- **Tests.** Every new rule or route gets a pytest test; every visible behaviour of the visor a
  Playwright test (mocking `/api`); plain logic a unit test next to it. Before finishing a
  backend change, `make coverage` lists the lines of the files you touched that no test runs: cover
  the ones that carry a rule or an error case.
- **Growing the visor.** `App.tsx` composes the page; each screen or reusable piece goes in its own
  file under `src/` (e.g. `src/messages/MessageList.tsx`), plain logic in `src/lib/` with its
  Vitest test. Data comes only through the typed `api` client, fetched in the component that shows
  it (the `useEffect` pattern in `App.tsx`, cancelled on unmount) and typed from `schema.d.ts`,
  never redeclared. Add a library only when the visor needs it, in its own pull request: a router
  (React Router) once there are several pages with their own URLs, TanStack Query once several
  components share or refresh the same data, a form library once forms need more validation than
  the browser's. The template generates the first two, with one cache policy and their tests, as
  the answer `visor=app`: `copier update --defaults --data visor=app` brings them cleanly while the
  project still has the example screen; after that, add them by hand.
  Style components with Tailwind utility classes in `className`; `src/index.css` only holds
  the theme and the base look of plain elements. A native `<dialog>` needs the class `m-auto`:
  Tailwind's reset removes the margin that centres it. For ready components, shadcn/ui (its CLI) in its own pull request.
- **SQL, no ORM.** Queries are plain SQL run with asyncpg, with `$1` parameters (never string
  formatting: ruff's `S608` rejects it), next to the code that uses them; rows become Pydantic models right there. Write the
  SQL yourself and do not add an ORM or a query builder: explicit SQL is easier to review and test.
  A query that always returns a row (`INSERT … RETURNING`, an aggregate) uses `fetch_one` or
  `fetch_value` from `db/pool.py`, typed and never None; `conn.fetchrow` and `conn.fetchval` are
  for a row that may not exist (None becomes a 404).
- **Migrations.** A schema change is a new file `backend/src/naia_sandbox/db/migrations/NNNN_short_name.sql`
  (next number). Never edit an applied migration: the runner stores checksums and refuses changed files.
  The runner is idempotent and takes a PostgreSQL advisory lock, so concurrent starts are safe.
  Each file runs in one transaction: a statement PostgreSQL refuses inside one (`CREATE INDEX
  CONCURRENTLY`) fails; the docstring of `db/migrate.py` says what to do instead.
- **Git worktrees.** Several worktrees can run `make setup`, `make check` and the tests at the same
  time. They share the local PostgreSQL, and each worktree has its own databases in it,
  a development database named by `bash scripts/db-name.sh` and its disposable `-test` database.
  The main checkout keeps `naia_sandbox` for development. `make db-up` creates them and writes the worktree's
  `NAIA_SANDBOX_DATABASE_URL` to its `backend/.env`, so `make`, the app and the CLI all use them. `make db-down`
  stops PostgreSQL for every checkout. A removed worktree's databases stay: `docker compose exec
  postgres psql -U naia_sandbox -l` lists them and `docker compose exec postgres dropdb -U naia_sandbox <name>` drops one.
- **No caching by default.** Every API response carries `Cache-Control: no-store` unless its route
  sets `Cache-Control` itself (`api/main.py`), so no shared cache serves one caller's response to
  another. Set it only on routes whose data is public; Vercel's CDN still skips the proxied `/api`
  until `frontend/vercel.json` turns `x-vercel-enable-rewrite-caching` back on for that path.
- **Configuration.** New settings go in `settings.py` with a local default and the `NAIA_SANDBOX_` prefix,
  and in `backend/.env.example`. Secrets never enter the repository; everything runs locally without credentials.
- **Library skills are generic; this file wins.** Where a linked library skill and this file or
  the project's own skills disagree, follow this project. Known differences: the `fastapi` skill
  runs the app with `fastapi dev` (here `make dev`) and suggests FastAPI's native OpenTelemetry,
  but Logfire traces the requests here (`observability.py`);
  it suggests SQLModel, but queries here are plain SQL with asyncpg ("SQL, no ORM");
  it presents FastAPI Cloud as the way to deploy, but this project deploys to Render ("Deploy");
  ty provides editor diagnostics and Pyright is required by CI;
  `logfire-instrumentation` suggests `logfire run` and its own `configure()`, but Logfire is
  configured once in `observability.py` (add `instrument_*()` calls there). Skip its first and last
  steps, signing in (`whoami`, `auth`, `projects`) and checking that data reached Logfire: work on
  the code without signing in, verify with pytest (tests never send) and, after a deploy, with
  `obs status`. Logfire accounts, projects and tokens are for the user.
- **No repeated work.** Read what the task needs, not every file. Run long commands (`make check`,
  Playwright) once at the end, in the background if your tool allows it, and do not spend turns
  saying they are still running.
- **File names.** Never give two files in one directory names that differ only in case, or in case
  and extension (`DayLine.tsx` next to `dayline.ts`): macOS and Windows treat them as one name and
  an import reaches the wrong file. `make check` rejects them (`scripts/check-file-names.sh`).
- **Generated files.** `backend/openapi.json`, `frontend/src/api/schema.d.ts` and the lockfiles are generated:
  regenerate them, never edit them by hand.
- **Dependencies.** uv and npm only install releases that are at least 7 days old, and Dependabot
  waits as long: a compromised release is usually found and withdrawn within days. A newer version
  fails to resolve, so pick an older one. Exempting a package for an urgent fix needs the user's
  go-ahead: `exclude-newer-package = { <name> = false }` in `backend/pyproject.toml`, or
  `npm install --min-release-age=0 <name>@<version>` in `frontend/`.
  Dependabot's updates within a range only change the lockfiles. Raise a range in
  `backend/pyproject.toml` or `frontend/package.json` only when the code needs the newer version:
  the template owns those lines, and `copier update` conflicts where both sides changed one.

## Commit style

This project's saved Copier answer is `commit_style=gitmoji`. Apply it to every new
agent-authored commit subject, PR title and final squash subject. Use one concise English
imperative sentence describing the result, without a trailing period; explain why in the body.

Format: `<emoji> <summary>`, with exactly one Unicode emoji and one space (no `:shortcodes:`).
Use this small Gitmoji-based vocabulary; choose the main purpose of a mixed change, not every
file it touches. A feature's tests and docs keep the feature category; separate test-only or
docs-only changes use their own category.

| Emoji | Purpose | Example |
| --- | --- | --- |
| ✨ | Feature, including the initial project | `✨ Add account export` |
| 🐛 | Bug fix | `🐛 Reject expired sessions` |
| 📝 | Documentation only | `📝 Explain local setup` |
| ♻️ | Refactoring without behavior changes | `♻️ Extract session lookup` |
| ✅ | Tests only | `✅ Cover expired sessions` |
| 👷 | CI and build workflows | `👷 Run browser tests in CI` |
| ⬆️ | Dependency upgrades | `⬆️ Upgrade FastAPI` |
| 🔧 | Configuration and other maintenance | `🔧 Configure the test database` |

The summary must make sense without the emoji: it is a visual cue, not the only explanation.

For the PR and squash, summarize the whole change; individual commits describe their own result.
Before merging, normalize the final PR title (including bot PRs), explicitly use it as the squash
subject, and verify the resulting commit on `main`. Do not rewrite existing commits to change
their style. Describe breaking changes and migration steps in words in the body and release notes.
This is not Conventional Commits and does not automate versions or changelogs; tools expecting
`feat:` / `fix:` need a separate project decision and configuration. No commit hook is required.

To change the saved choice, use `copier update --defaults --data commit_style=plain` (without
emojis) or `--data commit_style=gitmoji`. Commit `.copier-answers.yml` and the rendered instructions;
future updates keep that answer. Projects without this answer take `gitmoji` on their first update;
pass `--data commit_style=plain` on that update to retain the previous plain style.

## Deploy

The API runs on Render (Docker, Frankfurt, free plan) from `render.yaml`. Migrations run when it
starts (`NAIA_SANDBOX_MIGRATE_ON_START`, on by default here): the free plan has no pre-deploy step. Production PostgreSQL is Neon (EU region). Logfire receives the traces when `LOGFIRE_TOKEN` is set.
The one-time manual steps (accounts, secrets, variables) are in the README, "Deploy". Never create
or change cloud services without the user's explicit go-ahead.

## Template updates

The template owns the files it generated: an update rewrites the lines the template improved and
keeps the project's changes around them, and it conflicts only where both changed the same lines.
Three places are the project's alone and never conflict: the lines between `<!-- project:start -->`
and `<!-- project:end -->` in this file and in `README.md`, and `project.mk`. Every file the
project adds is its own too (routes, migrations, tests, screens, skills). So write the
project's instructions, introduction and make targets in those places, and leave the template's
text in `AGENTS.md`, `README.md`, the `Makefile`, `scripts/`, `.github/` and the skills it ships as
it is: a project that rewrites them resolves a conflict at each update that touches them.

The project can take later improvements of its template: with a clean worktree, run
`copier update --defaults` (add `--vcs-ref=HEAD` for the template's latest commit), resolve any
conflict markers, run `make setup` and `make check`, and open a pull request with the result.
Read the template's release notes first, from the project's version (`_commit` in
`.copier-answers.yml`) to the latest; the template's repository is `_src_path` there. They name any
new default the project would take and the `--data` that keeps the old behavior: tell the user
before taking one.
