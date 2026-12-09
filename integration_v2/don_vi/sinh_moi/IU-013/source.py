 105 | def build_trusted_mail(*, event, to, subject, text, locale=None):
 106 |     """Unsaved :class:`QueuedMail` from organiser-final content. No
 107 |     placeholder rendering — the caller asserts the strings are trusted.
 108 |     Markdown rendering of the body happens at send time via
 109 |     :func:`delivery_html_body`'s fallback."""
 110 |     return QueuedMail(
 111 |         event=event,
 112 |         to=to,
 113 |         subject=mark_safe(truncate_subject(subject)),  # noqa: S308 -- organiser-final content
 114 |         text=mark_safe(text),  # noqa: S308 -- organiser-final content
 115 |         locale=locale,
 116 |     )
