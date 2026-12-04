-- Weather warning updates that get worse are pushed again (api/_emergency_run.js escalation). Each claimed notice keeps
-- how dangerous NWS said it was (1 ordinary .. 5 emergency, api/_emergency.js nwsThreat) and when it ends, so a later
-- update (a tornado confirmed, a higher damage threat, a later end time) can be compared with what was already sent.
alter table push.sent add column if not exists threat smallint;
alter table push.sent add column if not exists ends timestamptz;
