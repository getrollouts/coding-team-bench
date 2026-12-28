"""Club Administration - Small Version (sections 1-4)

Shared types and constants for the club administration program.
"""

# Member CSV columns
MEMBER_COLUMNS = [
    "member_id", "first_name", "last_name", "birth_date", "street", "zip", "city",
    "email", "iban", "family_id", "status", "joined", "left"
]

# Valid fields for member changes
VALID_CHANGE_FIELDS = set(MEMBER_COLUMNS)

# Fee class order (priority)
FEE_CLASSES = ["honorary", "youth", "student", "pensioner", "adult"]

# Half year definitions
H1_START = (1, 1)    # January 1
H1_END = (6, 30)     # June 30
H2_START = (7, 1)    # July 1
H2_END = (12, 31)    # December 31
