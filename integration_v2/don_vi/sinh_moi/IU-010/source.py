  75 | def user_reviewer_teams_in_event(user, event):
  76 |     return [
  77 |         team
  78 |         for team in user.cached_teams
  79 |         if team.is_reviewer
  80 |         and team.organiser_id == event.organiser_id
  81 |         and (team.all_events or event.pk in team.limit_event_pks)
  82 |     ]
