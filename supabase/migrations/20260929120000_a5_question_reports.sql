-- A5: "Report a problem" on each question (D47).
-- Anyone using the app (signed in or not) can file a report; nobody can read reports through the API.
-- NV reads them in the Supabase dashboard (or Claude via SQL) and fixes the generator or the item.

create table public.reports (
  id bigint generated always as identity primary key,
  item_id text not null check (char_length(item_id) between 1 and 64),
  subject text not null check (char_length(subject) between 1 and 32),
  reason text not null check (reason in ('wrong_answer', 'unclear', 'display', 'other')),
  note text check (note is null or char_length(note) <= 1000),
  user_id uuid default auth.uid() references auth.users (id) on delete set null,
  status text not null default 'open' check (status in ('open', 'fixed', 'rejected')),
  created_at timestamptz not null default now()
);
create index reports_open_idx on public.reports (status, created_at desc);

alter table public.reports enable row level security;

-- insert only; a signed-in user can only file as themselves, an anonymous visitor files with no user id
create policy "reports: anyone can file" on public.reports for insert to anon, authenticated
  with check (user_id is null or user_id = (select auth.uid()));
