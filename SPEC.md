# SPEC: Sports Club Fee Management System

## Overview
A program to manage membership fees for a small sports club.

## Input Files
1. members.csv - Member information
2. bank.csv - Bank payment records

## Fee Rules
- Regular adults: 120 per year
- Children/teenagers under 18: 60 per year
- Students: 80 per year
- Pensioners: 80 per year
- Honorary members: 0 (no fee)
- Family cap: A family never pays more than 260 total
- Late joiners (after June 30): pay half for that year

## Payment Matching
- Match by member ID in reference
- Match by sender name (handle misspellings, initials, titles)
- Match by family name (Familie X)
- Handle partial payments, overpayments

## Output
- owed.csv: member_id, amount (only those who still owe)
- Reminder letters in output dir
- Yearly summary in output dir

## Assumptions
- Current year is 2026
- Joins after end of June means month > 6
- Family cap of 260 applies to total family fee
- Overpayments offset other family members
