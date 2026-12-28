"""Members current list (T03).

Produces F-01: members_current.csv with all members as of today,
after applying changes. Deleted members are anonymised.
"""


# Fields that should be emptied for deleted members per R-91
# R-91: first_name, last_name, street, zip, city, email and iban are empty,
# except first_name = 'deleted'
DELETED_FIELDS = ["last_name", "street", "zip", "city", "email", "iban"]


def generate_members_current(members, deleted_members):
    """Generate the current members list.

    Args:
        members: List of member dicts after applying changes
        deleted_members: List of member_ids that have been deleted (left)

    Returns:
        List of member dicts for F-01, sorted by member_id ascending.
        Deleted members have first_name='deleted' and PII fields empty.

    Rules:
        R-02: Sorted by member_id ascending
        R-11: Normalised names for comparison
    """
    deleted_set = set(deleted_members)
    result = []
    for member in members:
        member_id = member["member_id"]
        if member_id in deleted_set:
            # Anonymise deleted member: first_name = "deleted", PII fields empty
            anonymised = dict(member)
            anonymised["first_name"] = "deleted"
            for field in DELETED_FIELDS:
                anonymised[field] = ""
            result.append(anonymised)
        else:
            result.append(dict(member))

    # Sort by member_id ascending (R-02)
    result.sort(key=lambda m: m["member_id"])
    return result
