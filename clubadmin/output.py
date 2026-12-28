"""Members current output (T04).

Implements F-01: members_current.csv output.
"""
import pandas as pd


def write_members_current(members_df: pd.DataFrame, deleted_members: list) -> pd.DataFrame:
    """Output all members as of today after applying changes.

    Args:
        members_df: DataFrame of members after changes applied
        deleted_members: list of dicts for deleted members

    Returns:
        DataFrame with columns of members.csv, sorted by member_id.
        Deleted members have first_name='deleted', other PII fields empty.

    Rules:
        R-02: Sorted by member_id ascending.
        R-03: Member id format M followed by 4 digits.
    """
    if members_df is None:
        raise NotImplementedError

    # Define the expected columns
    expected_columns = [
        "member_id", "first_name", "last_name", "birth_date",
        "street", "zip", "city", "email", "iban", "family_id",
        "status", "joined", "left"
    ]

    # Ensure we have a proper DataFrame with the expected columns
    if members_df is None or members_df.empty:
        members_df = pd.DataFrame(columns=expected_columns)
    else:
        # Ensure all expected columns exist
        for col in expected_columns:
            if col not in members_df.columns:
                members_df[col] = ""
        members_df = members_df[expected_columns]

    # Ensure all columns are string type
    for col in expected_columns:
        members_df[col] = members_df[col].astype(str).replace("nan", "")

    # Make a copy to avoid modifying the original
    result = members_df.copy()

    # PII fields that should be emptied for deleted members
    # R-91: first_name='deleted', other PII fields empty
    all_non_id_fields = ["first_name", "last_name", "birth_date",
                         "street", "zip", "city", "email", "iban",
                         "family_id", "status", "joined", "left"]

    # Get the set of deleted member IDs
    deleted_ids = set()
    for dm in deleted_members:
        deleted_ids.add(dm["member_id"])

    # Anonymise deleted members that exist in members_df
    for member_id in deleted_ids:
        if member_id in result["member_id"].values:
            mask = result["member_id"] == member_id
            result.loc[mask, "first_name"] = "deleted"
            for field in all_non_id_fields[1:]:  # All except first_name
                result.loc[mask, field] = ""

    # Add deleted members that are NOT in members_df
    for dm in deleted_members:
        member_id = dm["member_id"]
        if member_id in result["member_id"].values:
            continue  # Already handled above
        # Create a row for the deleted member
        row = {"member_id": member_id, "first_name": "deleted"}
        for field in all_non_id_fields[1:]:  # All except first_name
            row[field] = ""
        # Create a DataFrame with explicit string dtype for all columns
        new_row_df = pd.DataFrame([row])
        for col in expected_columns:
            if col not in new_row_df.columns:
                new_row_df[col] = ""
        new_row_df = new_row_df[expected_columns]
        result = pd.concat([result, new_row_df], ignore_index=True)

    # Ensure all columns are string type
    for col in expected_columns:
        result[col] = result[col].astype(str).replace("nan", "")

    # Sort by member_id ascending (R-02)
    result = result.sort_values("member_id").reset_index(drop=True)

    return result
