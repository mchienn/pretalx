 126 |     def form_valid(self, form):
 127 |         if not change_password_after_reset(
 128 |             self.kwargs.get("token"), form.cleaned_data["password"]
 129 |         ):
 130 |             return self.token_invalid()  # pragma: no cover
 131 |         messages.success(self.request, phrases.cfp.auth_reset_success)
 132 |         return redirect(
 133 |             reverse("cfp:event.login", kwargs={"event": self.request.event.slug})
 134 |         )
