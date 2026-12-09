 175 | def delivery_html(mail):
 176 |     """Build the full HTML payload of ``mail`` for SMTP delivery: the
 177 |     body (via :func:`delivery_html_body`) wrapped in the styled email
 178 |     layout."""
 179 |     event = mail.event
 180 |     sig = None
 181 |     if event:
 182 |         sig = event.mail_settings["signature"]
 183 |         if sig.strip().startswith("-- "):
 184 |             sig = sig.strip()[3:].strip()
 185 |     html_context = {
 186 |         "body": delivery_html_body(mail),
 187 |         "event": event,
 188 |         "color": (event.primary_color if event else "")
 189 |         or settings.DEFAULT_EVENT_PRIMARY_COLOR,
 190 |         "locale": mail.locale,
 191 |         "rtl": mail.locale in settings.LANGUAGES_BIDI,
 192 |         "subject": mail.subject,
 193 |         "signature": sig,
 194 |     }
 195 |     return get_template("mail/mailwrapper.html").render(html_context)
