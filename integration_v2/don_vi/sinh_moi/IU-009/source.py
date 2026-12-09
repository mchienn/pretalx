  92 | def get_login_redirect(request):
  93 |     """Get a redirect to the best choice of login pages with
  94 |     ?next= pointing at the current path (or an exising ?next).
  95 |     """
  96 |     params = request.GET.copy()
  97 |     next_url = params.pop("next", [request.path])[0] or request.path
  98 |     extra_params = params.urlencode()
  99 |     htmx = is_htmx(request)
 100 |     if htmx and (current_url := get_htmx_current_url(request)):
 101 |         # We were called for a background fragment, so our own path and query
 102 |         # are not somewhere the user can be returned to.
 103 |         next_url, extra_params = current_url, ""
 104 |     login_url = build_login_redirect_url(
 105 |         getattr(request, "event", None),
 106 |         next_url,
 107 |         orga=request.path.startswith("/orga"),
 108 |         absolute=True,
 109 |         extra_params=extra_params,
 110 |     )
 111 |     if htmx:
 112 |         return htmx_redirect(login_url)
 113 |     return redirect(login_url)
