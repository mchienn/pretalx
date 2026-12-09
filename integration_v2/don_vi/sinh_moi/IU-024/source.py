 197 | @transaction.atomic
 198 | def change_password_after_reset(token, new_password):
 199 |     """Calls change_password after validating the token and locking the user
 200 |     to prevent concurrent updates."""
 201 |     if not token:
 202 |         return False
 203 |     user = (
 204 |         User.objects.select_for_update(of=("self",))
 205 |         .filter(pw_reset_token=token, pw_reset_time__gte=now() - dt.timedelta(days=1))
 206 |         .first()
 207 |     )
 208 |     if user is None:
 209 |         return False
 210 |     change_password(user, new_password)
 211 |     return True
