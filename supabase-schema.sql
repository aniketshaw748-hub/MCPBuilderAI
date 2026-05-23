-- MCPBuilderAI — Supabase schema. Run once in your Supabase project's SQL editor.

create table if not exists projects (
  id                 uuid primary key default gen_random_uuid(),
  created_at         timestamptz default now(),
  source_url         text not null,
  source_type        text not null check (source_type in ('github', 'website', 'akaunting_demo')),
  status             text not null default 'pending' check (status in ('pending', 'scanning', 'reviewing', 'generating', 'deployed', 'failed')),
  classification     jsonb,
  detected_actions   jsonb,
  proposed_tools     jsonb,
  confirmed_tools    jsonb,
  generated_code     text,
  mcp_url            text,
  error              text,
  -- Real-time scan progress reported by the background task.
  current_step       text,
  fetch_progress     jsonb,
  -- Backend wiring for non-demo projects.
  backend_config     jsonb,
  tool_test_results  jsonb
);

create index if not exists idx_projects_status     on projects(status);
create index if not exists idx_projects_created_at on projects(created_at desc);

-- Single-tenant for the hackathon. No RLS — the service role bypasses it anyway.
alter table projects disable row level security;
