 177 | @transaction.atomic
 178 | def change_password(user, new_password):
 179 |     """Set ``new_password``, clear any pending reset token, send the
 180 |     confirmation mail and log the change."""
 181 |     user.set_password(new_password)
 182 |     user.pw_reset_token = None
 183 |     user.pw_reset_time = None
 184 |     user.save(update_fields=["password", "pw_reset_token", "pw_reset_time"])
 185 | 
 186 |     send_system_mail(
 187 |         subject=PASSWORD_CHANGED_SUBJECT,
 188 |         text=PASSWORD_CHANGED_TEXT,
 189 |         to=user.email,
 190 |         locale=user.locale,
 191 |         context_kwargs={"user": user},
 192 |     )
 193 | 
 194 |     user.log_action("pretalx.user.password.update")
