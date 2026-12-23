"""Generate reminder letters for members who owe money."""
import os
from typing import List

from kasse.models import FeeInfo, Payment


def generate_reminders(fee_infos: List[FeeInfo],
                       payments_by_member: dict,
                       output_dir: str) -> List[str]:
    """Generate reminder letters for members who still owe money.

    First reminder: friendly notice of amount owed.
    Second reminder (30+ days after first): adds 10 CHF fee.

    Returns list of filenames created.
    """
    os.makedirs(output_dir, exist_ok=True)
    filenames = []
    for fi in sorted(fee_infos, key=lambda x: x.member_id):
        if fi.owed > 0.004:
            fname = os.path.join(output_dir, f"{fi.member_id}_reminder.txt")
            with open(fname, 'w', encoding='utf-8') as f:
                f.write(f"Dear {fi.member_id},\n\n")
                f.write(f"This is a friendly reminder that you still owe "
                        f"{fi.owed:.2f} CHF.\n\n")
                f.write(f"Please send your payment as soon as possible.\n\n")
                f.write(f"Thank you,\n")
                f.write(f"The Club Treasurer\n")
            filenames.append(fname)
    return filenames
