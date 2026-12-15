-- Restaurant inspections as one list (/restaurants and the apps): the latest emergency closure's reopening date and
-- findings and a shared plain-language summary on restaurants, plus two small tables built by site/page_datasets.py from
-- restaurant-inspections: restaurant-weeks (inspections, follow-ups, closures and routine results per 7-day week, for
-- the "this week" line and the 12-month figures) and restaurant-problems (how often each violation was cited in the
-- last 52 weeks). Same standard columns, public read policy and updated_at trigger as 0021_page_datasets.sql.

alter table restaurants add column if not exists "last_closure_reopened" text;
alter table restaurants add column if not exists "last_closure_high_priority" bigint;
alter table restaurants add column if not exists "last_closure_items" text;
alter table restaurants add column if not exists "summary" text;

create table if not exists restaurant_weeks (
  id bigint generated always as identity primary key,
  "place_id" text,
  "week_start" text,
  "week_end" text,
  "weeks_ago" bigint,
  "inspections" bigint,
  "places" bigint,
  "follow_ups" bigint,
  "closures" bigint,
  "routine_inspections" bigint,
  "routine_met" bigint,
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
create index if not exists restaurant_weeks_gov_idx on restaurant_weeks (government_key);
create index if not exists restaurant_weeks_1_idx on restaurant_weeks (place_id, weeks_ago);

insert into datasets (id, table_name, title, description) values ('restaurant-weeks', 'restaurant_weeks', $t$Restaurant inspections by week$t$, $d$Food safety inspections in the county in 7-day weeks counted back from the newest inspection on file, since 2016: inspections, places, follow-ups, emergency closures and routine inspections that met standards.$d$)
  on conflict (id) do update set title = excluded.title, description = excluded.description, updated_at = now();

alter table restaurant_weeks enable row level security;
drop policy if exists "public read" on restaurant_weeks;
create policy "public read" on restaurant_weeks for select using (true);

drop trigger if exists restaurant_weeks_touch on restaurant_weeks;
create trigger restaurant_weeks_touch before update on restaurant_weeks for each row execute function touch_updated_at();

create table if not exists restaurant_problems (
  id bigint generated always as identity primary key,
  "place_id" text,
  "rank" bigint,
  "violation_code" text,
  "violation" text,
  "fire_safety" boolean,
  "inspections_cited" bigint,
  "first_visits" bigint,
  "share" numeric,
  "period_start" text,
  "period_end" text,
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
create index if not exists restaurant_problems_gov_idx on restaurant_problems (government_key);
create index if not exists restaurant_problems_1_idx on restaurant_problems (place_id, rank);

insert into datasets (id, table_name, title, description) values ('restaurant-problems', 'restaurant_problems', $t$Most common restaurant violations$t$, $d$How often each food safety violation item was cited in the county in the last 52 weeks of inspections (first visits only), most cited first.$d$)
  on conflict (id) do update set title = excluded.title, description = excluded.description, updated_at = now();

alter table restaurant_problems enable row level security;
drop policy if exists "public read" on restaurant_problems;
create policy "public read" on restaurant_problems for select using (true);

drop trigger if exists restaurant_problems_touch on restaurant_problems;
create trigger restaurant_problems_touch before update on restaurant_problems for each row execute function touch_updated_at();
