  18 | def can_delete_access_code(access_code) -> bool:
  19 |     """True iff ``access_code`` has not been used by any submission."""
  20 |     return not access_code.submissions.exists()
