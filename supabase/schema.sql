-- Run once in Supabase: SQL Editor > New query > paste > Run.
create table if not exists public.tips (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  seat_no int not null default 0 check (seat_no between 0 and 40),
  kind text not null default 'other',
  body text not null check (char_length(body) between 15 and 600),
  source_url text,
  name text,
  status text not null default 'pending' check (status in ('pending','approved','rejected')),
  reviewed_at timestamptz,
  ip_hash text
);
create index if not exists tips_status_idx on public.tips (status, created_at desc);
create index if not exists tips_ip_idx on public.tips (ip_hash, created_at desc);
-- Lock the table: only the server (service key) can read or write it.
alter table public.tips enable row level security;
