-- Applied to Supabase project iitm-practice (xvmautbrrhlymlkjzhlf) on 2026-09-28 via the Supabase MCP (D41).
-- A2 (IITM Practice): per-user progress sync, spaced repetition, private pack

create table public.attempts (
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  item_id text not null,
  correct boolean not null default false,
  tries integer not null default 0 check (tries >= 0),
  wrong integer not null default 0 check (wrong >= 0),
  ms bigint not null default 0 check (ms >= 0),
  at bigint not null default 0,              -- client time (ms) of the last attempt; used to merge devices
  reps integer not null default 0,
  interval_days integer not null default 0,
  ease real not null default 2.5,
  due date,
  updated_at timestamptz not null default now(),
  primary key (user_id, item_id)
);
create index attempts_user_due_idx on public.attempts (user_id, due);

create table public.flags (
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  item_id text not null,
  created_at timestamptz not null default now(),
  primary key (user_id, item_id)
);

create table public.activity_days (
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  day date not null,
  primary key (user_id, day)
);

-- emails allowed to read the private pack; managed by the owner in the dashboard / SQL editor only
create table public.private_access (
  email text primary key check (email = lower(email)),
  note text,
  created_at timestamptz not null default now()
);

create table public.private_items (
  id text primary key,
  subject text not null,
  payload jsonb not null,
  created_at timestamptz not null default now()
);
create index private_items_subject_idx on public.private_items (subject);

alter table public.attempts enable row level security;
alter table public.flags enable row level security;
alter table public.activity_days enable row level security;
alter table public.private_access enable row level security;
alter table public.private_items enable row level security;

create policy "attempts: own rows" on public.attempts for all to authenticated
  using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "flags: own rows" on public.flags for all to authenticated
  using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "activity_days: own rows" on public.activity_days for all to authenticated
  using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);

-- a signed-in user can see only their own allowlist entry, never change it
create policy "private_access: read own" on public.private_access for select to authenticated
  using (email = lower((select auth.jwt()) ->> 'email'));

-- private items: read-only, and only for allowlisted emails
create policy "private_items: allowlisted read" on public.private_items for select to authenticated
  using (exists (select 1 from public.private_access pa where pa.email = lower((select auth.jwt()) ->> 'email')));

-- Data (not in git: private pack is third-party text, D31): 245 rows (169 function + 76 stdin/stdout, D44) in private_items (subject 'python') from
-- data/questions/python.jsonl, and one private_access row for the owner's email.
