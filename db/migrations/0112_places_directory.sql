-- Places directory: indexed state, county and municipal places in the federated /state/county/city hierarchy,
-- with canonical scope paths, local URLs, millage ranges, adopted budgets, debt and latest audit finding counts.
-- Built by site/places_page.py. Same standard columns, public read policy and updated_at trigger as 0021_page_datasets.sql.

create table if not exists places_directory (
  id bigint generated always as identity primary key,
  "place_id" text,
  "tier" text,
  "state_code" text,
  "state_name" text,
  "state_slug" text,
  "county_slug" text,
  "city_slug" text,
  "name" text,
  "short_name" text,
  "scope_path" text,
  "local_href" text,
  "status" text,
  "governments_count" bigint,
  "millage_min" numeric,
  "millage_max" numeric,
  "budget_total" numeric,
  "debt_total" numeric,
  "audit_findings" bigint,
  "source_url" text,
  gov_id text,
  government_key text references governments(key),
  origin text not null default 'manual',
  ingest_run_id bigint references ingest_runs(id),
  record_hash text not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (origin, record_hash)
);
create index if not exists places_directory_tier_idx on places_directory ("tier", "state_slug");
create index if not exists places_directory_scope_idx on places_directory ("scope_path");
create index if not exists places_directory_gov_id_idx on places_directory (gov_id);

insert into datasets (id, table_name, title, description) values ('places-directory', 'places_directory', $t$Places directory$t$, $d$Indexed state, county and municipal places in the federated /state/county/city hierarchy, with canonical scope paths, local URLs, millage ranges, adopted budgets, debt and latest audit finding counts.$d$)
  on conflict (id) do update set title = excluded.title, description = excluded.description, updated_at = now();

alter table places_directory enable row level security;
drop policy if exists "public read" on places_directory;
create policy "public read" on places_directory for select using (true);

drop trigger if exists places_directory_touch on places_directory;
create trigger places_directory_touch before update on places_directory for each row execute function touch_updated_at();
