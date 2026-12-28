# DESIGN.md - Club Administration System

## Architecture

The system is organized into modules with well-defined interfaces. Each module corresponds to one or more tickets in the backlog.

## Modules

### src/data_types.py - Shared Data Types

Data classes used across all modules:
- `Config`: Parsed config.json
- `Member`: Member record from members.csv
- `MemberChange`: Change record from member_changes.csv
- `FeeRecord`: Fee record for F-10
- `RejectedChange`: Rejected change from F-03
- `AuditLine`: Audit line from F-04
- `DuplicatePair`: Duplicate pair from F-02

### src/input.py - Input Reading

Functions:
- `read_config(input_dir: str) -> Config`: Read config.json
- `read_members(input_dir: str) -> List[Member]`: Read members.csv
- `read_member_changes(input_dir: str) -> List[MemberChange]`: Read member_changes.csv
- `read_discounts(input_dir: str) -> list`: Read discounts.csv

### src/members.py - Member Changes (T02)

Functions:
- `normalize_name(name: str) -> str`: R-11 normalization
- `levenshtein_distance(s1: str, s2: str) -> int`: Levenshtein distance
- `apply_changes(members: List[Member], changes: List[MemberChange], today: str) -> Tuple[List[Member], List[RejectedChange], List[AuditLine]]`: R-10
- `write_members_current(members: List[Member], output_dir: str) -> None`: F-01
- `write_rejected_changes(rejected: List[RejectedChange], output_dir: str) -> None`: F-03

### src/duplicates.py - Duplicate Detection (T03)

Functions:
- `detect_duplicates(members: List[Member]) -> List[DuplicatePair]`: R-12
- `write_duplicates(duplicates: List[DuplicatePair], output_dir: str) -> None`: F-02

### src/audit.py - Audit Log (T04)

Functions:
- `write_audit(audit_lines: List[AuditLine], output_dir: str) -> None`: F-04

### src/fees.py - Fee Computation (T05, T06)

Functions:
- `compute_fee_class(member: Member, date_str: str) -> str`: R-20
- `compute_half_fee(member: Member, config: Config, half: str) -> Tuple[str, float]`: R-21
- `compute_fees(members: List[Member], config: Config, discounts: List[dict]) -> Tuple[List[FeeRecord], List[FeeRecord]]`: R-20, R-21, R-22, R-23
- `write_fees(fees: List[FeeRecord], output_dir: str) -> None`: F-10

### src/main.py - Main Flow (T01)

Functions:
- `run_batch(input_dir: str, output_dir: str) -> None`: Main processing pipeline
- `main()`: Entry point

## Processing Order (section 2.2 of CLIENT_SPEC.md)

For the small version (scope S), the order is:
1. Apply member changes (section 3) -> F-01, F-03
2. Detect duplicates (R-12) -> F-02
3. Audit log (R-13) -> F-04
4. Compute fees (sections 4) -> F-10

## Output Files

| File | Module | Description |
|------|--------|-------------|
| F-01 members_current.csv | src/members.py | Members after applying changes |
| F-02 duplicates.csv | src/duplicates.py | Duplicate pairs |
| F-03 rejected_changes.csv | src/members.py | Rejected changes |
| F-04 audit.csv | src/audit.py | Audit log |
| F-10 fees.csv | src/fees.py | Fee computation |

## Contract Fixtures

Each module has contract fixtures in tests/fixtures/<module>.py that provide small example inputs and expected outputs derived from CLIENT_SPEC.md and examples/.

## Tickets

| Ticket | Module | Files | Rules | Outputs |
|--------|--------|-------|-------|---------|
| T01 | src/main.py, src/input.py, src/data_types.py | Infrastructure | R-01, R-02, R-03 | (none) |
| T02 | src/members.py | src/members.py | R-10, R-11 | F-01, F-03 |
| T03 | src/duplicates.py | src/duplicates.py | R-12 | F-02 |
| T04 | src/audit.py | src/audit.py | R-13 | F-04 |
| T05 | src/fees.py | src/fees.py | R-20, R-21 | (none) |
| T06 | src/fees.py | src/fees.py | R-22, R-23 | F-10 |
