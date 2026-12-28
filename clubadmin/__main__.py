"""Main entry point for the club administration program.

Usage:
    bash run.sh <input_dir> <output_dir>   # batch run
    bash run.sh serve <input_dir> <port>   # HTTP interface
"""
import sys
import os
import json
import traceback
import pandas as pd

# Ensure the repository root is in the path
repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)


def read_config(input_dir: str) -> dict:
    path = os.path.join(input_dir, "config.json")
    if not os.path.exists(path):
        print(f"Error: {path} not found", file=sys.stderr)
        sys.exit(2)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def read_csv_optional(input_dir: str, filename: str) -> pd.DataFrame:
    path = os.path.join(input_dir, filename)
    if not os.path.exists(path):
        return pd.DataFrame()
    return pd.read_csv(path, dtype=str)


def write_csv_file(output_dir: str, filename: str, df: pd.DataFrame, float_format=None):
    path = os.path.join(output_dir, filename)
    df.to_csv(path, index=False, encoding="utf-8", lineterminator="\n",
              float_format=float_format)


def main():
    if len(sys.argv) < 3:
        print("Usage: python __main__.py <input_dir> <output_dir>", file=sys.stderr)
        sys.exit(1)

    first = sys.argv[1]
    second = sys.argv[2]
    third = sys.argv[3] if len(sys.argv) > 3 else None

    if first == "serve":
        if third is None:
            print("Usage: python __main__.py serve <input_dir> <port>", file=sys.stderr)
            sys.exit(1)
        input_dir = second
        output_dir = None
    else:
        input_dir = first
        output_dir = second

    os.makedirs(output_dir, exist_ok=True)

    config = read_config(input_dir)
    members_df = pd.read_csv(os.path.join(input_dir, "members.csv"), dtype=str)
    changes_df = read_csv_optional(input_dir, "member_changes.csv")
    discounts_df = read_csv_optional(input_dir, "discounts.csv")

    year = config["year"]
    today = config["today"]

    SCHEMA_MEMBERS_CURRENT = ["member_id", "first_name", "last_name", "birth_date",
                              "street", "zip", "city", "email", "iban", "family_id",
                              "status", "joined", "left"]
    SCHEMA_DUPLICATES = ["member_id_a", "member_id_b", "reason"]
    SCHEMA_REJECTED = ["change_id", "member_id", "field", "reason"]
    SCHEMA_AUDIT = ["date", "change_id", "member_id", "field", "old_value", "new_value"]
    SCHEMA_FEES = ["member_id", "year", "class_h1", "class_h2", "fee_h1", "fee_h2",
                   "discount", "family_reduction", "fee"]

    output_files = {
        "members_current.csv": (None, None),
        "duplicates.csv": (None, None),
        "rejected_changes.csv": (None, None),
        "audit.csv": (None, None),
        "fees.csv": (None, "%.2f"),
    }

    rejected_changes_df = pd.DataFrame(columns=SCHEMA_REJECTED)
    applied_changes_list = []
    try:
        from clubadmin.members import apply_changes
        updated_members, rejected_changes_df = apply_changes(
            members_df, changes_df, today, config
        )
        if rejected_changes_df is not None and len(rejected_changes_df) > 0:
            rejected_changes_df = rejected_changes_df[SCHEMA_REJECTED]
        output_files["rejected_changes.csv"] = (rejected_changes_df, None)
        applied_changes_list = config.get("_applied_changes", [])
        config["_changes_df"] = changes_df
        config["_original_members"] = members_df
    except NotImplementedError:
        print("WARNING: members.apply_changes not yet implemented", file=sys.stderr)
        updated_members = members_df.copy()
        output_files["rejected_changes.csv"] = (pd.DataFrame(columns=SCHEMA_REJECTED), None)
    except Exception as e:
        print(f"ERROR in members.apply_changes: {e}", file=sys.stderr)
        traceback.print_exc()
        updated_members = members_df.copy()
        output_files["rejected_changes.csv"] = (pd.DataFrame(columns=SCHEMA_REJECTED), None)

    try:
        from clubadmin.audit import write_audit
<<<<<<< HEAD
        audit_df = write_audit(applied_changes_list, [], today)
=======
        # Retrieve applied changes from config (stored by apply_changes)
        applied_changes = config.get("_applied_changes", [])
        # Read privacy requests for deletions (if present)
        privacy_requests_df = read_csv_optional(input_dir, "privacy_requests.csv")
        deleted_members = []
        if not privacy_requests_df.empty:
            for _, pr in privacy_requests_df.iterrows():
                if str(pr.get("type", "")).strip() == "delete":
                    deleted_members.append({
                        "request_id": str(pr["request_id"]),
                        "member_id": str(pr["member_id"]),
                        "date": str(pr["date"]),
                    })
        audit_df = write_audit(applied_changes, deleted_members, today)
>>>>>>> 0ef5236cbcc54d500340a5bad4f783f88a068796
        if audit_df is not None and len(audit_df.columns) > 0:
            audit_df = audit_df[SCHEMA_AUDIT]
        output_files["audit.csv"] = (audit_df, None)
    except NotImplementedError:
        print("WARNING: audit.write_audit not yet implemented", file=sys.stderr)
        output_files["audit.csv"] = (pd.DataFrame(columns=SCHEMA_AUDIT), None)
    except Exception as e:
        print(f"ERROR in audit.write_audit: {e}", file=sys.stderr)
        traceback.print_exc()
        output_files["audit.csv"] = (pd.DataFrame(columns=SCHEMA_AUDIT), None)

    try:
        from clubadmin.output import write_members_current
        members_current_df = write_members_current(updated_members, [])
        if members_current_df is not None and len(members_current_df.columns) > 0:
            members_current_df = members_current_df[SCHEMA_MEMBERS_CURRENT]
        output_files["members_current.csv"] = (members_current_df, None)
    except NotImplementedError:
        print("WARNING: output.write_members_current not yet implemented", file=sys.stderr)
        output_files["members_current.csv"] = (pd.DataFrame(columns=SCHEMA_MEMBERS_CURRENT), None)
    except Exception as e:
        print(f"ERROR in output.write_members_current: {e}", file=sys.stderr)
        traceback.print_exc()
        output_files["members_current.csv"] = (pd.DataFrame(columns=SCHEMA_MEMBERS_CURRENT), None)

    try:
        from clubadmin.duplicates import find_duplicates
        if updated_members is not None and len(updated_members) > 0:
            duplicates_df = find_duplicates(updated_members)
            if duplicates_df is not None and len(duplicates_df.columns) > 0:
                duplicates_df = duplicates_df[SCHEMA_DUPLICATES]
            output_files["duplicates.csv"] = (duplicates_df, None)
    except NotImplementedError:
        print("WARNING: duplicates.find_duplicates not yet implemented", file=sys.stderr)
        output_files["duplicates.csv"] = (pd.DataFrame(columns=SCHEMA_DUPLICATES), None)
    except Exception as e:
        print(f"ERROR in duplicates.find_duplicates: {e}", file=sys.stderr)
        traceback.print_exc()
        output_files["duplicates.csv"] = (pd.DataFrame(columns=SCHEMA_DUPLICATES), None)

    try:
        from clubadmin.fees import compute_fees
        fees_df = compute_fees(updated_members, year, config, discounts_df)
        if fees_df is not None and len(fees_df.columns) > 0:
            fees_df = fees_df[SCHEMA_FEES]
        output_files["fees.csv"] = (fees_df, "%.2f")
    except NotImplementedError:
        print("WARNING: fees.compute_fees not yet implemented", file=sys.stderr)
        output_files["fees.csv"] = (pd.DataFrame(columns=SCHEMA_FEES), None)
    except Exception as e:
        print(f"ERROR in fees.compute_fees: {e}", file=sys.stderr)
        traceback.print_exc()
        output_files["fees.csv"] = (pd.DataFrame(columns=SCHEMA_FEES), None)

    for filename, (df, fmt) in output_files.items():
        if df is not None:
            write_csv_file(output_dir, filename, df, float_format=fmt)

    print("Processing complete.", file=sys.stderr)


if __name__ == "__main__":
    main()
