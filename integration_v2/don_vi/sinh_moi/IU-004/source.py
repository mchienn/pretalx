 352 | def render_markdown_abslinks(text: str) -> str:
 353 |     """Process markdown and cleans HTML in a text input, but use absolute links instead
 354 |     of safelink redirects."""
 355 |     return render_markdown(text, cleaner=abslink_cleaner())
