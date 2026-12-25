-- Amendment 3 (2026, HJR 1F), approved by voters on Nov 3, 2026 (site/amendment3_data.py): the homestead exemption and
-- assessment caps by tax year, the state's estimate of what each Bay County government will collect less, and when each
-- change starts. Shown on /public-money/amendment-3, the tax calculator, Exemptions and My Address. Same standard
-- columns, public read policy and updated_at trigger as 0021_page_datasets.sql.

create table if not exists homestead_exemption_schedule (
  id bigint generated always as identity primary key,
  "tax_year" bigint,
  "bills_mailed" text,
  "fiscal_year" text,
  "rules" text,
  "school_exempt" numeric,
  "non_school_exempt" numeric,
  "new_resident_non_school_exempt" numeric,
  "non_homestead_cap_pct" numeric,
  "homestead_cap_pct" numeric,
  "estimate" boolean,
  "note" text,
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
create index if not exists homestead_exemption_schedule_gov_idx on homestead_exemption_schedule (government_key);
create index if not exists homestead_exemption_schedule_gov_id_idx on homestead_exemption_schedule (gov_id);
create index if not exists homestead_exemption_schedule_tax_year_idx on homestead_exemption_schedule ("tax_year");

insert into datasets (id, table_name, title, description) values ('homestead-exemption-schedule', 'homestead_exemption_schedule', $t$Homestead exemption by tax year$t$, $d$The homestead exemption and assessment caps for each tax year, before and after Amendment 3 (approved Nov 3, 2026): dollars of assessed value taken off school taxes and off county, city and special-district taxes, the amount for newer Florida residents, and the yearly caps on assessed value growth.$d$)
  on conflict (id) do update set title = excluded.title, description = excluded.description, updated_at = now();

alter table homestead_exemption_schedule enable row level security;
drop policy if exists "public read" on homestead_exemption_schedule;
create policy "public read" on homestead_exemption_schedule for select using (true);

drop trigger if exists homestead_exemption_schedule_touch on homestead_exemption_schedule;
create trigger homestead_exemption_schedule_touch before update on homestead_exemption_schedule for each row execute function touch_updated_at();

create table if not exists amendment_3_budget_impact (
  id bigint generated always as identity primary key,
  "government" text,
  "fiscal_year" text,
  "tax_roll_year" bigint,
  "revenue_change" numeric,
  "fy2026_levy" numeric,
  "share_of_fy2026_levy" numeric,
  "estimate_by" text,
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
create index if not exists amendment_3_budget_impact_gov_idx on amendment_3_budget_impact (government_key);
create index if not exists amendment_3_budget_impact_gov_id_idx on amendment_3_budget_impact (gov_id);
create index if not exists amendment_3_budget_impact_fiscal_year_idx on amendment_3_budget_impact ("fiscal_year");

insert into datasets (id, table_name, title, description) values ('amendment-3-budget-impact', 'amendment_3_budget_impact', $t$Amendment 3: what local governments will collect less$t$, $d$The Florida Revenue Estimating Conference's estimate (July 10, 2026) of the property tax each Bay County government will no longer collect because of Amendment 3, by fiscal year, at today's tax rates; plus the statewide total.$d$)
  on conflict (id) do update set title = excluded.title, description = excluded.description, updated_at = now();

alter table amendment_3_budget_impact enable row level security;
drop policy if exists "public read" on amendment_3_budget_impact;
create policy "public read" on amendment_3_budget_impact for select using (true);

drop trigger if exists amendment_3_budget_impact_touch on amendment_3_budget_impact;
create trigger amendment_3_budget_impact_touch before update on amendment_3_budget_impact for each row execute function touch_updated_at();

create table if not exists amendment_3_timeline (
  id bigint generated always as identity primary key,
  "date" date,
  "when" text,
  "event" text,
  "detail" text,
  "status" text,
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
create index if not exists amendment_3_timeline_gov_idx on amendment_3_timeline (government_key);
create index if not exists amendment_3_timeline_gov_id_idx on amendment_3_timeline (gov_id);
create index if not exists amendment_3_timeline_date_idx on amendment_3_timeline ("date");

insert into datasets (id, table_name, title, description) values ('amendment-3-timeline', 'amendment_3_timeline', $t$Amendment 3: when each change starts$t$, $d$Dates for Amendment 3: on the ballot, the vote (statewide and Bay County results), when it takes effect, the first tax bills it lowers and the later steps in 2028 to 2030.$d$)
  on conflict (id) do update set title = excluded.title, description = excluded.description, updated_at = now();

alter table amendment_3_timeline enable row level security;
drop policy if exists "public read" on amendment_3_timeline;
create policy "public read" on amendment_3_timeline for select using (true);

drop trigger if exists amendment_3_timeline_touch on amendment_3_timeline;
create trigger amendment_3_timeline_touch before update on amendment_3_timeline for each row execute function touch_updated_at();
