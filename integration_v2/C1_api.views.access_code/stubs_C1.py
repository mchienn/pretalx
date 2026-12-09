"""Bảng cấu hình stub theo bước lắp C1.

Giá trị là alias đã import trong module gọi, tức các target cần monkeypatch.
Test I6 có thể dùng bảng này để dựng stub theo step; module nền của pretalx
dùng thật, module ngoài C1 khác vẫn là stub.
"""

CLUSTER_MODULES = (
    "api.views.access_code",
    "submission.domain.access_code",
    "common.exceptions",
    "mail.domain.queue",
    "mail.domain.render",
    "mail.domain.send",
    "person.domain.queries.profile",
)

INSTALL_ORDER = (
    "api.views.access_code",
    "submission.domain.access_code",
    "common.exceptions",
    "mail.domain.queue",
    "mail.domain.render",
    "mail.domain.send",
    "person.domain.queries.profile",
)

# patch target -> module được thay thế. Patch target luôn là tên được import
# vào phía gọi; không patch định nghĩa gốc ở module phía dưới.
INTERFACE_STUBS = {
    0: {
        "pretalx.api.views.access_code.can_delete_access_code":
            "pretalx.submission.domain.access_code",
    },
    1: {
        "pretalx.submission.domain.access_code.SubmissionError":
            "pretalx.common.exceptions",
        "pretalx.submission.domain.access_code.save_draft":
            "pretalx.mail.domain.queue",
        "pretalx.submission.domain.access_code.build_trusted_mail":
            "pretalx.mail.domain.render",
        "pretalx.submission.domain.access_code.send_draft":
            "pretalx.mail.domain.send",
        "pretalx.submission.domain.access_code.speaker_by_email":
            "pretalx.person.domain.queries.profile",
    },
}

BACK_EDGE_STUBS = {
    # Khi queue đã là thật nhưng render/send chưa được lắp.
    3: {
        "pretalx.mail.domain.queue.render_template_to_mail":
            "pretalx.mail.domain.render",
        "pretalx.mail.domain.queue.send_draft":
            "pretalx.mail.domain.send",
    },
    # Khi render đã là thật, nhưng module common.exceptions là thật từ bước 2.
    # QueuedMail thuộc mail.models, ngoài C1, nên vẫn được stub.
    4: {
        "pretalx.mail.domain.render.QueuedMail": "pretalx.mail.models",
    },
    # send → render là cạnh ngược; render đã được lắp ở bước 4.
    5: {},
}

EXTERNAL_STUBS = (
    "pretalx.mail.models.QueuedMail",  # ngoài C1, không phải module nền
    # Các phụ thuộc ngoài cụm chỉ được stub tại alias mà ca I6 thực sự đi qua.
)


def real_modules(step: int) -> tuple[str, ...]:
    """Modules đã lắp thật sau khi hoàn tất step (0-based)."""
    if step < 0 or step >= len(INSTALL_ORDER):
        raise ValueError(f"step phải thuộc 0..{len(INSTALL_ORDER) - 1}")
    return INSTALL_ORDER[: step + 1]


def stubbed_modules(step: int) -> tuple[str, ...]:
    """Modules C1 còn stub sau khi hoàn tất step (0-based)."""
    real = set(real_modules(step))
    return tuple(module for module in CLUSTER_MODULES if module not in real)
