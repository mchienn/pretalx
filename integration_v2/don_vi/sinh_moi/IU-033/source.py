 111 | def question_scope_speakers(event, submissions=None):
 112 |     """The speakers covered by a question-statistics scope."""
 113 |     if submissions is None:
 114 |         return submitters_for_event(event, include_bare=True)
 115 |     return submitters_for_event(event).filter(submissions__in=submissions).distinct()
