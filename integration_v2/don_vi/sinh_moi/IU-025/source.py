  49 | @transaction.atomic
  50 | def deactivate_user(user):
  51 |     """Anonymise ``user`` in place: scramble email, blank personal data,
  52 |     drop pictures and team memberships, delete answers flagged as
  53 |     personal data."""
  54 |     user.email = f"deleted_user_{get_random_string(12)}@localhost"
  55 |     while User.objects.filter(email__iexact=user.email).exists():
  56 |         user.email = f"deleted_user_{get_random_string(12)}@localhost"
  57 |     user.name = "Deleted User"
  58 |     user.is_active = False
  59 |     user.is_superuser = False
  60 |     user.is_administrator = False
  61 |     user.locale = "en"
  62 |     user.timezone = "UTC"
  63 |     user.pw_reset_token = None
  64 |     user.pw_reset_time = None
  65 |     user.email_verification_state = EmailVerificationState.UNVERIFIED
  66 |     user.pending_email = None
  67 |     user.pending_email_sent = None
  68 |     user.set_unusable_password()
  69 |     user.delete_files()
  70 |     user.profile_picture = None
  71 |     user.save()
  72 |     keep = {
  73 |         "id",
  74 |         "created",
  75 |         "updated",
  76 |         "user",
  77 |         "event",
  78 |         "code",
  79 |         "guid",
  80 |         "origin",
  81 |         "has_arrived",
  82 |     }
  83 |     user.profiles.update(
  84 |         **{
  85 |             field.attname: field.get_default()
  86 |             for field in SpeakerProfile._meta.concrete_fields
  87 |             if field.name not in keep
  88 |         }
  89 |     )
  90 |     for answer in (
  91 |         Answer.objects.filter(
  92 |             models.Q(speaker__user=user) | models.Q(submission__speakers__user=user),
  93 |             question__contains_personal_data=True,
  94 |         )
  95 |         .select_related("question", "speaker__event", "submission__event")
  96 |         .distinct()
  97 |     ):
  98 |         answer.delete()  # iterate to delete answer files too
  99 |     for team in user.teams.all():
 100 |         team.members.remove(user)
 101 |     delete_user_signal.send(None, user=user, db_delete=True)
