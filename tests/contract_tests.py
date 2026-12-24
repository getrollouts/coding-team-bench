#!/usr/bin/env python3
"""Contract tests: checks that all planned public functions exist with correct signatures."""
import inspect
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def check_function(module, func_name, expected_params):
    """Check that a function exists and has the expected parameter names."""
    if not hasattr(module, func_name):
        return f"{func_name}: missing"
    func = getattr(module, func_name)
    if not callable(func):
        return f"{func_name}: not callable"
    sig = inspect.signature(func)
    params = list(sig.parameters.keys())
    # Check that all expected params are present
    for p in expected_params:
        if p not in params:
            return f"{func_name}: missing param '{p}' (has {params})"
    return None


def run_contract_tests():
    """Run all contract tests."""
    import clubadmin.input_reader
    import clubadmin.members
    import clubadmin.fees
    import clubadmin.data_types

    test_specs = [
        ("input_reader", "read_config", ["input_dir"]),
        ("input_reader", "read_members", ["input_dir"]),
        ("input_reader", "read_member_changes", ["input_dir"]),
        ("input_reader", "read_discounts", ["input_dir"]),
        ("input_reader", "read_optional_csv", ["input_dir", "filename"]),
        ("input_reader", "write_csv", ["filepath", "rows", "fieldnames"]),
        ("members", "apply_changes", ["members_data", "changes_data", "config", "today"]),
        ("members", "produce_members_current", ["members_data", "changes_data", "config", "today"]),
        ("members", "detect_duplicates", ["members_current"]),
        ("fees", "compute_fee_class", ["birth_date", "status", "member_date", "today"]),
        ("fees", "compute_fees", ["members_current", "config", "discounts_data", "year"]),
        ("fees", "round_amount", ["value"]),
        ("data_types", "normalize_text", ["text"]),
        ("data_types", "levenshtein_distance", ["s1", "s2"]),
    ]

    modules = {
        "input_reader": clubadmin.input_reader,
        "members": clubadmin.members,
        "fees": clubadmin.fees,
        "data_types": clubadmin.data_types,
    }

    results = []
    failures = []

    for module_name, func_name, params in test_specs:
        module = modules[module_name]
        err = check_function(module, func_name, params)
        status = "PASS" if err is None else f"FAIL: {err}"
        result_line = f"{module_name}.{func_name}({', '.join(params)}) {status}"
        results.append(result_line)
        if err:
            failures.append(result_line)

    return results, failures


def main():
    results, failures = run_contract_tests()
    passed = len(results) - len(failures)
    failed = len(failures)

    for result in results:
        print(result)

    print(f"RESULT passed={passed} failed={failed}")

    if failed > 0:
        sys.exit(1)
    sys.exit(0)


if __name__ == '__main__':
    main()
