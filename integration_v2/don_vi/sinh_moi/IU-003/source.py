 358 | def render_mail_body(text: str) -> str:
 359 |     """Render a placeholder-substituted mail body to HTML.
 360 | 
 361 |     Identical to :func:`render_markdown_abslinks` in everything except
 362 |     the underlying cleaner: :func:`mail_body_cleaner` skips autolinking
 363 |     inside ``<span>`` and ``<div>`` wrappers, which is how the untrusted
 364 |     placeholder classes fence off their output. Organiser-authored bare
 365 |     URLs in the surrounding template text are still autolinked."""
 366 |     return render_markdown(text, cleaner=mail_body_cleaner())
