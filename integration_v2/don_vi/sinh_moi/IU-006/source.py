  45 | def htmx_redirect(url):
  46 |     """Tell HTMX to navigate to the redirect URL rather than following and rendering it."""
  47 |     response = HttpResponse(status=286)
  48 |     response["HX-Redirect"] = str(url)
  49 |     return response
