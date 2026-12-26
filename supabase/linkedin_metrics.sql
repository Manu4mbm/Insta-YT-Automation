-- LinkedIn results tracking (applied 26 Dec 2026 as migration linkedin_metrics_and_scorecard)
alter table public.linkedin_posts add column if not exists pillar text; -- explainer | toolkit | field_lesson | old_system

create table if not exists public.linkedin_metrics (
  id bigint generated always as identity primary key,
  account text not null,
  slug text not null references public.linkedin_posts(slug) on update cascade on delete cascade,
  measured_at timestamptz not null default now(),
  likes integer not null default 0,
  comments integer not null default 0,
  shares integer not null default 0,
  followers integer,
  impressions integer -- only when the owner reads it out from LinkedIn analytics; never estimated
);
alter table public.linkedin_metrics enable row level security;
create index if not exists linkedin_metrics_slug_time on public.linkedin_metrics (slug, measured_at desc);

create or replace view public.linkedin_scorecard with (security_invoker = true) as
select p.account, p.slug, p.pillar, p.media_type, p.posted_at,
       round((extract(epoch from (m.measured_at - p.posted_at)) / 86400)::numeric, 1) as age_days,
       m.likes, m.comments, m.shares, m.followers, m.impressions, m.measured_at
from public.linkedin_posts p
join lateral (select * from public.linkedin_metrics x where x.slug = p.slug order by x.measured_at desc limit 1) m on true
where p.status = 'posted';
