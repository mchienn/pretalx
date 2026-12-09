 185 | def count_missing_answers(question, *, filter_speakers=None, filter_talks=None):
 186 |     """How many answers are missing for ``question``.
 187 | 
 188 |     Only meaningful for submission and speaker questions; reviewer questions
 189 |     return ``0``. Pass ``filter_speakers`` or ``filter_talks`` (querysets) to
 190 |     restrict the scope.
 191 |     """
 192 |     answers = question.answers.all()
 193 |     filter_talks = filter_talks or Submission.objects.none()
 194 |     filter_speakers = filter_speakers or SpeakerProfile.objects.none()
 195 |     if filter_speakers or filter_talks:
 196 |         answers = answers.filter(
 197 |             Q(speaker__in=filter_speakers) | Q(submission__in=filter_talks)
 198 |         )
 199 |     answer_count = answers.count()
 200 |     if question.target == QuestionTarget.SUBMISSION:
 201 |         submissions = filter_talks or question.event.submissions.all()
 202 |         return max(submissions.count() - answer_count, 0)
 203 |     if question.target == QuestionTarget.SPEAKER:
 204 |         speakers = filter_speakers or submitters_for_event(
 205 |             question.event, include_bare=True
 206 |         )
 207 |         return max(speakers.count() - answer_count, 0)
 208 |     return 0
