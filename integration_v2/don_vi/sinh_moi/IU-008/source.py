  76 | def build_login_redirect_url(
  77 |     event, return_path, *, fragment=None, orga=False, absolute=False, extra_params=""
  78 | ):
  79 |     if event is None:
  80 |         login_url = reverse("orga:login")
  81 |     else:
  82 |         url = event.orga_urls.login if orga else event.urls.login
  83 |         login_url = url.full() if absolute else str(url)
  84 |     if fragment:
  85 |         return_path = f"{return_path}#{fragment}"
  86 |     result = f"{login_url}?next={quote(return_path)}"
  87 |     if extra_params:
  88 |         result = f"{result}&{extra_params}"
  89 |     return result
