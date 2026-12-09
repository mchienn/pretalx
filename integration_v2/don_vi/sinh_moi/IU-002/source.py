  48 | def actions_by(person):
  49 |     return (
  50 |         ActivityLog.objects.filter(person=person)
  51 |         .select_related("event")
  52 |         .prefetch_related("person__profile_picture", generic_event_prefetch())
  53 |     )
