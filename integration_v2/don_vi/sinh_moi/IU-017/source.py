 156 | def send_system_mail(
 157 |     *,
 158 |     subject,
 159 |     text,
 160 |     to: str,
 161 |     event=None,
 162 |     locale=None,
 163 |     context_kwargs=None,
 164 |     safe_extra_context=None,
 165 | ):
 166 |     """Render and dispatch a *pretalx → user* notification: password
 167 |     resets, password / email change confirmations, organiser team
 168 |     invites, :func:`pretalx.event.domain.mail.send_orga_mail`.
 169 | 
 170 |     Async — defers to :func:`task_send_transient`. Always pins to the
 171 |     global backend (a broken event SMTP must not block password resets);
 172 |     ``event`` only informs placeholder resolution and body styling. Not
 173 |     persisted, not signalled, no audit log.
 174 | 
 175 |     Not for event-shaped correspondence (speaker invitations, schedule
 176 |     notifications, …) — those want the event's From: line; render via
 177 |     :func:`render_to_mail` or :func:`render_template_to_mail` and
 178 |     dispatch through :func:`send_draft` (after :func:`save_draft`) or
 179 |     :func:`send_transient`.
 180 |     """
 181 |     mail = render_to_mail(
 182 |         subject_template=subject,
 183 |         text_template=text,
 184 |         event=event,
 185 |         locale=locale,
 186 |         context_kwargs=context_kwargs,
 187 |         safe_extra_context=safe_extra_context,
 188 |     )
 189 |     mail.to = to
 190 |     send_transient(mail, force_global_backend=True)
