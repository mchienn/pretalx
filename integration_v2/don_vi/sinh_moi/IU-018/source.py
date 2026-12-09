 241 | def deliver_persisted(mail):
 242 |     """Synchronously deliver a saved :class:`QueuedMail` over SMTP.
 243 | 
 244 |     No DB writes, no signals, no logging. Renders the body and pushes it
 245 |     via the event's SMTP backend (or the global one for eventless mails).
 246 |     Raises :class:`SendMailException` when no reachable recipient is
 247 |     left, and otherwise whatever the SMTP backend raises.
 248 |     """
 249 |     recipients = to_recipients(mail.to)
 250 |     for speaker in mail.to_speakers.select_related("user"):
 251 |         if email := speaker.effective_email:
 252 |             recipients.append(email)
 253 |         else:
 254 |             logger.warning(
 255 |                 "Skipping delivery of mail %s to speaker %s: no effective email",
 256 |                 mail.pk,
 257 |                 speaker.code,
 258 |             )
 259 |     if not recipients:
 260 |         raise SendMailException(
 261 |             f"No reachable recipients for mail {mail.pk}: none of its "
 262 |             "recipients has an email address."
 263 |         )
 264 |     deliver_payload(
 265 |         event=mail.event,
 266 |         to=recipients,
 267 |         subject=mail.prefixed_subject,
 268 |         body=delivery_text(mail),
 269 |         html=delivery_html(mail),
 270 |         reply_to=to_recipients(mail.reply_to),
 271 |         cc=to_recipients(mail.cc),
 272 |         bcc=to_recipients(mail.bcc),
 273 |         attachments=mail.attachments,
 274 |     )
