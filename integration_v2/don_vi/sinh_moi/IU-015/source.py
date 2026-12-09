 151 | def delivery_html_body(mail):
 152 |     """Return the sanitised HTML body of ``mail`` — the same markup the
 153 |     recipient will see, without the outer mail-wrapper layout. The
 154 |     inner part of :func:`delivery_html`; also used directly by the
 155 |     organiser outbox / mail-log preview views, so the preview matches
 156 |     the delivered body byte-for-byte."""
 157 |     if mail.text_html is not None:
 158 |         # Already rendered at render_template_to_mail time (markdown +
 159 |         # bleach via render_mail_body, with user-controlled substitutions
 160 |         # escaped and wrapped in <span>/<div>). Stored in the DB as a
 161 |         # plain string; re-mark safe for template rendering.
 162 |         return mark_safe(mail.text_html)  # noqa: S308  -- rendered via render_mail_body at creation
 163 |     # No placeholder-rendered HTML available — the mail was constructed
 164 |     # directly (literal string) or the organiser edited the draft body
 165 |     # after rendering (see ``MailDetailForm.save``). Fall back to the
 166 |     # legacy markdown/bleach pipeline, which autolinks bare URLs in
 167 |     # organiser-typed text as before. This path is safe only for text
 168 |     # that is fully organiser- or system-controlled; user-content
 169 |     # placeholders are already pre-sanitised in their plain variant so
 170 |     # they cannot re-inject HTML or markdown links when this fallback
 171 |     # runs.
 172 |     return render_markdown_abslinks(mail.text)
