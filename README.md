# MCPBuilderAI

Paste any website or GitHub repo URL → get a deployed Model Context Protocol
(MCP) server you can connect to Claude, ChatGPT, or Cursor.

Stack: Next.js 15 frontend + FastAPI Python backend + Supabase (Postgres) +
Gemini 2.5 Flash (scan) + Llama 3.3 70B via Groq (tool design) + Cloudflare
Workers (deployed MCP target).

---

## First-time local setup

Two terminals. ~5 minutes including dependency installs.

### 1. Backend (Python, port 8000)

```bash
cd backend
python -m venv .venv
source .venv/Scripts/activate          # Windows; macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# .env already populated with the project's API keys (gitignored)
python -m uvicorn app.main:app --reload --port 8000
```

### 2. Frontend (Next.js, port 3000)

```bash
# from the repo root
npm install
npx shadcn@latest init -d -y           # only first time
npx shadcn@latest add -y button input card badge dialog progress label textarea switch separator sonner
npm run dev
```

Open <http://localhost:3000>.

### 3. Supabase schema

The `projects` table needs to exist in Supabase before any scan will work.
Run [`supabase-schema.sql`](supabase-schema.sql) once in your Supabase project's
SQL editor. The same schema as the existing automcp project — if you reuse the
same Supabase project, this is already applied.

---

## Folder layout

```
MCPBuilderAI/
├── app/                            Next.js App-Router pages (UI only)
│   ├── page.tsx                       landing
│   ├── scan/[id]/page.tsx             scan progress
│   ├── confirm/[id]/page.tsx          tool review
│   ├── connect/[id]/page.tsx          backend connection
│   ├── map/[id]/page.tsx              endpoint mapping + tests
│   └── success/[id]/page.tsx          MCP URL + install snippets
├── components/                     React components
├── lib/
│   ├── api-client.ts                  fetch wrapper using NEXT_PUBLIC_BACKEND_URL
│   ├── types.ts                       shared TypeScript types
│   └── utils.ts                       cn() and friends
├── backend/                        FastAPI service
│   ├── app/
│   │   ├── main.py                    FastAPI + CORS + /health + /api/*
│   │   ├── config.py                  pydantic-settings
│   │   ├── models.py                  Pydantic models
│   │   ├── db.py                      async wrappers around supabase-py
│   │   ├── demo.py                    Akaunting demo data
│   │   ├── routes/                    one router per concern
│   │   ├── scanner/                   github + classify + filter + Gemini extract
│   │   ├── generator/                 Groq tool designer + Worker code renderer
│   │   ├── deployer/                  Cloudflare Workers upload
│   │   ├── clients/                   gemini, groq, supabase_client
│   │   └── backend_auth/              4 user-auth schemes
│   ├── templates/
│   │   └── mcp-server.ts.tmpl         Cloudflare Worker template (JS)
│   ├── requirements.txt
│   ├── Dockerfile                     for later deploy
│   ├── .env                           gitignored
│   └── .env.example
├── supabase-schema.sql
├── package.json
└── README.md
```

---

## What the user sees

1. Paste a GitHub repo URL or website URL.
2. Live progress: reading source → classifying → extracting actions → designing tools.
3. Review the 5–10 designed tools, rename / edit descriptions / toggle off.
4. (Real path) Enter the API base URL and auth (Basic / Bearer / API Key Header / API Key Query).
5. (Real path) Review each tool's endpoint and click "Test all tools".
6. When all tools pass, click "Generate & Deploy MCP".
7. Get a `*.workers.dev` URL + install snippets for Claude Desktop / Cursor / Claude.ai.

The Akaunting demo button on the landing page is a one-click shortcut that
ships an MCP with baked-in mock data.

---

## API keys you need (already in `.env`)

| Key | Where to get one | Used for |
|---|---|---|
| `GEMINI_API_KEY` | https://aistudio.google.com/apikey | scanner (Gemini 2.5 Flash) |
| `GROQ_API_KEY` | https://console.groq.com/keys | tool designer (Llama 3.3 70B) |
| `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY` | Supabase dashboard | projects table |
| `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_WORKERS_SUBDOMAIN` | Cloudflare dashboard | Workers deploy target |
| `GITHUB_TOKEN` | optional | bumps GitHub API rate limit (public repos work without it) |
