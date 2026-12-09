  56 | def send_access_code(access_code, *, user, recipient, subject, text) -> bool:
  57 |     """Send the access-code invitation mail to the given recipient and
  58 |     record the action in the access code's log. Returns whether the mail
  59 |     was handed over for delivery.
  60 | 
  61 |     ``subject`` and ``text`` are organiser-authored and represent the
  62 |     final text; there is no placeholder rendering here."""
  63 |     speaker = speaker_by_email(access_code.event, recipient)
  64 |     mail = build_trusted_mail(
  65 |         event=access_code.event,
  66 |         to=None if speaker else recipient,
  67 |         subject=subject,
  68 |         text=text,
  69 |         locale=get_language(),
  70 |     )
  71 |     save_draft(mail, to_speakers=[speaker] if speaker else None)
  72 |     send_draft(mail, requestor=user)
  73 |     mail.refresh_from_db(fields=["state"])
  74 |     if mail.state == QueuedMailStates.DRAFT:
  75 |         return False
  76 |     access_code.log_action(
  77 |         "pretalx.access_code.send", person=user, orga=True, data={"email": recipient}
  78 |     )
  79 |     return True
