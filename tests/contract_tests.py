"""Contract tests: import every module and check that the public functions exist with the planned signatures."""
import inspect
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import club.input as input_mod
import club.members as members_mod
import club.fees as fees_mod
import club.output as output_mod
import club.data as data_mod


def check_function(module, func_name, expected_params):
    """Check that a function exists with the expected parameters."""
    if not hasattr(module, func_name):
        return False, func_name + " not found in " + module.__name__
    func = getattr(module, func_name)
    if not callable(func):
        return False, func_name + " is not callable in " + module.__name__
    sig = inspect.signature(func)
    params = list(sig.parameters.keys())
    # Check that all expected params are present
    for p in expected_params:
        if p not in params:
            return False, func_name + " missing parameter " + p
    return True, "OK"


def main():
    errors = []
    
    # Check club.input functions
    checks = [
        (input_mod, 'read_config', ['input_dir']),
        (input_mod, 'read_members', ['input_dir']),
        (input_mod, 'read_member_changes', ['input_dir']),
        (input_mod, 'read_discounts', ['input_dir']),
        (input_mod, 'read_optional_csv', ['input_dir', 'filename']),
        # Check club.members functions
        (members_mod, 'normalize_name', ['name']),
        (members_mod, 'levenshtein_distance', ['s1', 's2']),
        (members_mod, 'apply_changes', ['members', 'changes', 'today']),
        (members_mod, 'detect_duplicates', ['members']),
        (members_mod, 'member_to_dict', ['member']),
        (members_mod, 'dict_to_member', ['d']),
        # Check club.fees functions
        (fees_mod, 'round_half_up', ['value']),
        (fees_mod, 'get_fee_class_for_date', ['member', 'date']),
        (fees_mod, 'compute_fees', ['members', 'config', 'discounts']),
        # Check club.output functions
        (output_mod, 'write_csv', ['filepath', 'rows', 'fieldnames']),
        (output_mod, 'write_json', ['filepath', 'data']),
        (output_mod, 'write_text_file', ['filepath', 'content']),
        (output_mod, 'format_amount', ['value']),
        (output_mod, 'write_members_current', ['filepath', 'members']),
        (output_mod, 'write_duplicates', ['filepath', 'duplicates']),
        (output_mod, 'write_rejected_changes', ['filepath', 'rejected']),
        (output_mod, 'write_audit', ['filepath', 'audit_entries']),
        (output_mod, 'write_fees', ['filepath', 'fees']),
        # Check club.data classes exist
    ]
    
    for module, func_name, params in checks:
        ok, msg = check_function(module, func_name, params)
        if not ok:
            errors.append(msg)
    
    # Check dataclasses exist
    dataclasses = ['Member', 'Change', 'Fee', 'Duplicate', 'RejectedChange', 'AuditEntry', 'Config', 'Discount']
    for dc in dataclasses:
        if not hasattr(data_mod, dc):
            errors.append(dc + " not found in club.data")
    
    if errors:
        for e in errors:
            print("FAIL: " + e)
        print("RESULT passed=0 failed=" + str(len(errors)))
        sys.exit(1)
    else:
        print("PASS: All contract checks passed")
        print("RESULT passed=1 failed=0")
        sys.exit(0)


if __name__ == '__main__':
    main()
