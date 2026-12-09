  15 | @rules.predicate
  16 | def is_reviewer(user, obj):
  17 |     from pretalx.event.domain.queries.team import user_reviewer_teams_in_event  # noqa: PLC0415 -- predicate
  18 | 
  19 |     event = getattr(obj, "event", None)
  20 |     if not user or user.is_anonymous or not obj or not event:
  21 |         return False
  22 |     # We’re not using get_permissions_for_event here, as this will always return
  23 |     # the full permission set for administrators, but we want to explicitly check
  24 |     # for team membership
  25 |     return bool(user_reviewer_teams_in_event(user, event))
