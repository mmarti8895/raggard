"""Validate a compact, non-authorizing diagnostic frame."""

import re

_NUMBER = rb"(?:0|[1-9][0-9]?)"
_FRAME = re.compile(rb"\[" + _NUMBER + rb"(?:," + _NUMBER + rb"){8}\]")


def validate(raw: bytes) -> list[int]:
    if type(raw) is not bytes or len(raw) > 64 or not _FRAME.fullmatch(raw):
        raise ValueError("13")

    values = [int(field) for field in raw[1:-1].split(b",")]
    (
        identity,
        rights,
        impersonation,
        home,
        ordinary,
        flagged,
        reparse,
        unknown,
        overflow,
    ) = values
    if identity == 0:
        if any(values):
            raise ValueError("13")
        return values

    privileges_valid = (rights in (1, 4, 5, 6) and impersonation in (10, 11)) or (
        rights == 3 and impersonation in (12, 13)
    )
    total = ordinary + flagged + reparse + unknown
    homes_valid = (
        (home == 1 and total == overflow == 0)
        or (home == 2 and 1 <= total <= 32 and unknown == overflow == 0)
        or (
            home == 3
            and (
                (unknown > 0 and total <= 32 and overflow == 0)
                or (total == 0 and overflow in (0, 1))
            )
        )
    )
    if identity != 1 or not privileges_valid or not homes_valid:
        raise ValueError("13")
    return values
