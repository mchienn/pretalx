  27 | def is_htmx(request):
  28 |     return bool(request.headers.get("HX-Request"))
