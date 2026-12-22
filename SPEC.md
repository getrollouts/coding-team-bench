# SPEC.md - Sports Club Fee Management System

## Overview
A program to manage member fees for a small sports club with ~180 members.

## Input Files
1. members.csv - Member information
2. bank.csv - Bank payments

## Output
- owed.csv with columns: member_id, amount

## Fee Rules
1. Regular adults: 120
2. Children/teenagers under 18: 60
3. Students: 80
4. Pensioners: 80
5. Honorary members: 0

## Family Cap
A family never pays more than 260 in total.

## Late Joiners
Anyone who joins after June 30 pays half for that year.

## Payment Matching
- Match by member number in reference
- Match by name (handle misspellings)
- Match by family name
- Handle split payments and overpayments
