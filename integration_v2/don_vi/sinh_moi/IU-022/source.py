  16 | def speaker_by_email(event, email):
  17 |     profiles = submitters_for_event(event, include_bare=True).filter(
  18 |         effective_email__iexact=email
  19 |     )
  20 |     profile = (
  21 |         profiles.annotate(
  22 |             has_submissions=Exists(SpeakerRole.objects.filter(speaker=OuterRef("pk")))
  23 |         )
  24 |         .order_by("-has_submissions", "pk")
  25 |         .first()
  26 |     )
  27 |     if profile:
  28 |         profile.event = event
  29 |     return profile
