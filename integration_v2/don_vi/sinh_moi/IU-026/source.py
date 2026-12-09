 150 | @transaction.atomic
 151 | def reset_password(user, *, event=None, orga=False, log_actor=None, mail_text=None):
 152 |     """Mint a fresh ``pw_reset_token`` and queue the recovery mail.
 153 | 
 154 |     ``log_actor`` (orga who triggered the reset on behalf of the user)
 155 |     is logged on the activity entry; ``orga=True`` flips the recovery
 156 |     URL onto the orga namespace."""
 157 |     user.pw_reset_token = get_random_string(32)
 158 |     user.pw_reset_time = now()
 159 |     user.save(update_fields=["pw_reset_token", "pw_reset_time"])
 160 | 
 161 |     send_system_mail(
 162 |         subject=PASSWORD_RESET_SUBJECT,
 163 |         text=mail_text or PASSWORD_RESET_TEXT,
 164 |         to=user.email,
 165 |         event=event,
 166 |         locale=user.locale,
 167 |         safe_extra_context={
 168 |             "url": get_password_reset_url(user, event=event, orga=orga)
 169 |         },
 170 |         context_kwargs={"user": user},
 171 |     )
 172 |     user.log_action(
 173 |         action="pretalx.user.password.reset", person=log_actor, orga=bool(log_actor)
 174 |     )
