"""Dispatch revision requests back to the freelancer.

1 free revision per deliverable. 2nd+ triggers a $50 revision fee quote
to the CLIENT (or charges the ORDER's held margin — operator decides).
"""
from __future__ import annotations

from typing import Any

from shared.db import execute, fetch_one

from .. import config
from ..assign import upwork_messenger


def dispatch(assignment_id: int, revision_notes: str, drive_folder: str) -> dict[str, Any]:
    delivery = fetch_one(
        "SELECT id, revision_count FROM bot17_deliveries WHERE assignment_id=%s",
        (assignment_id,),
    )
    rev_count = (delivery["revision_count"] if delivery else 0) + 1
    is_free = rev_count == 1
    msg = (
        f"Revision #{rev_count}:\n\n{revision_notes}\n\n"
        f"Updated files back into the same folder: {drive_folder}\n\n"
    )
    if is_free:
        msg += "This is the one free revision for this deliverable. Thanks!"
    else:
        msg += (
            f"This is a paid revision (${config.revision_fee_usd()}). "
            "The client has been quoted separately."
        )
    upwork_messenger.send_brief(assignment_id, msg, drive_folder)
    if delivery:
        execute(
            "UPDATE bot17_deliveries SET revision_count=%s WHERE id=%s",
            (rev_count, delivery["id"]),
        )
    return {"revision": rev_count, "free": is_free}
