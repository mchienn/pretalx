  94 |     def __init__(self, **kwargs):
  95 |         # An alias tells Django the caller configures this backend, not MAILERS:
  96 |         # https://docs.djangoproject.com/en/6.1/howto/mailers-migration/#migrating-to-mailers-email-backends
  97 |         super().__init__(alias="event", **kwargs)
