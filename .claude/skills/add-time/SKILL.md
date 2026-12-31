---
name: add-time
description: Add screen time for today in Felix Gear Wars, for one family member or for everyone, in minutes. Grants stack and are applied on each device within a minute when it is signed in. Use when asked to add time, give Felix or Athena more time, or run /add-time <who> <minutes>.
---

# Add screen time

A grant is one row in `public.fgw_time_grants` in the Family Supabase project `twvqvutrcobedvuhnzxq`. The game reads today's rows for `everyone` and for the chosen reader, and adds each row's minutes once per device. Rows stack. Write them with the Supabase connector (`execute_sql`). No connector: say so and stop.

## 1. Read the request

- `who`: `everyone`, or a family member's first name (Athena, Felix, Ying, Jimmy, or any name on the roster).
- `minutes`: a whole number from 1 to 120. Anything else: stop and say what is allowed.

If either is missing, ask once in one line.

## 2. Resolve the reader

For a name, look it up in the roster copy (the id is the same one the game stores):

```sql
select source_id, name, role from public.fgw_readers where lower(name) = lower('<name>');
```

No row: stop and list the names that exist. Use `source_id` as the reader. For `everyone`, use the text `everyone`.

## 3. Add the grant

```sql
insert into public.fgw_time_grants (reader, minutes, granted_by)
values ('<everyone or source_id>', <minutes>, 'add-time skill')
returning id, reader, minutes, granted_at;
```

Only this insert. Do not change any other table, and do not write an email address or a name into `granted_by`.

## 4. Check and report

```sql
select reader, sum(minutes) as minutes_today
from public.fgw_time_grants
where granted_at >= date_trunc('day', now()) and reader in ('everyone', '<source_id if any>')
group by reader;
```

Report in one or two lines: who got how many minutes, and that it stacks on today's time. Say that the device applies it within a minute when Felix or Athena is signed in on it. Say that a device that is not signed in will apply it when it next signs in.

## Notes

- The limit is per device for the parts that are not grants (the day's used time). A grant is the only thing this skill changes.
- Parents (role `parent`) with no limit today are not affected by a grant.
- Do not run migrations here. The table is `supabase/004_fgw_time_grants.sql` and is already applied.
