---
name: add-time
description: Add screen time for today in Felix Gear Wars, for one family member or for everyone, in minutes, or end today for them. Grants stack and are applied on each device within a minute when it is signed in. Use when asked to add time, give Felix or Athena more time, end play for today, or run /add-time <who> <minutes|end>.
---

# Add screen time, or end today

Each row is in `public.fgw_time_grants` in the Family Supabase project `twvqvutrcobedvuhnzxq`. A row has a `kind`: `add` (minutes) or `end` (stops play for the day). The game reads today's rows for `everyone` and for the chosen reader, and applies each row once per device. Grants stack. Write with the Supabase connector (`execute_sql`). No connector: say so and stop.

## 1. Read the request

- `who`: `everyone`, or a family member's first name (Athena, Felix, Ying, Jimmy, or any name on the roster).
- `what`: either `end`, or a whole number of minutes from 1 to 120.

If either is missing, ask once in one line.

## 2. Resolve the reader

For a name, look it up in the roster copy (the id is the same one the game stores):

```sql
select source_id, name, role from public.fgw_readers where lower(name) = lower('<name>');
```

No row: stop and list the names that exist. Use `source_id` as the reader. For `everyone`, use the text `everyone`.

## 3a. Add time

```sql
insert into public.fgw_time_grants (reader, minutes, kind, granted_by)
values ('<everyone or source_id>', <minutes>, 'add', 'add-time skill')
returning id, reader, minutes, granted_at;
```

## 3b. End today

Only when `what` is `end`. This stops play for the day for that person (or everyone) on each signed-in device. A device that is playing gets a 2 minute countdown; a device that isn't gets a "sorry, the game is done today" card at once.

```sql
insert into public.fgw_time_grants (reader, minutes, kind, granted_by)
values ('<everyone or source_id>', 0, 'end', 'add-time skill')
returning id, reader, kind, granted_at;
```

Say in one line that this ends play for the day, and that it can't be undone from here: adding time after it does not restart play.

Only this insert. Do not change any other table, and do not write an email address or a name into `granted_by`.

## 4. Check and report

```sql
select kind, reader, sum(minutes) as minutes_today, count(*) as rows
from public.fgw_time_grants
where granted_at >= date_trunc('day', now()) and reader in ('everyone', '<source_id if any>')
group by kind, reader;
```

Report in one or two lines: who got how many minutes (or that play ended today), and that a device applies it within about a minute when Felix or Athena is signed in on it. A device that is not signed in applies it when it next signs in.

## Notes

- Parents (role `parent`) with no limit today are not affected by a grant.
- Do not run migrations here. The table and `kind` column are in `supabase/004_fgw_time_grants.sql` and `supabase/005_fgw_time_end.sql`, both applied.
