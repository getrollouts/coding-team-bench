"""Tests for T13: Bookkeeping (R-50, R-51, F-30, F-31, F-32)."""
import unittest
import tempfile
import shutil
from unittest import TestCase

from clubadmin.bookkeeping import create_journal


def _make_openitem(member_id, year, kind, date, amount_original, amount_open=0, event_id=''):
    return {
        'member_id': member_id, 'year': year, 'kind': kind, 'date': date,
        'amount_original': amount_original, 'amount_open': amount_open, 'event_id': event_id,
    }


def _make_allocation(booking_id, date, member_id, rule, item_year, item_kind, amount, item_date=''):
    return {
        'booking_id': booking_id, 'date': date, 'member_id': member_id, 'rule': rule,
        'item_year': item_year, 'item_kind': item_kind, 'amount': amount, 'item_date': item_date,
    }


def _make_expense(receipt_id, date, account, amount, text, paid_from='bank'):
    return {
        'receipt_id': receipt_id, 'date': date, 'account': account,
        'amount': amount, 'text': text, 'paid_from': paid_from,
    }


def _make_unmatched(booking_id, date, amount, sender, reference, reason='no_match'):
    return {
        'booking_id': booking_id, 'date': date, 'amount': amount,
        'sender': sender, 'reference': reference, 'reason': reason,
    }


def _make_donation(booking_id, date, amount, sender=''):
    return {
        'booking_id': booking_id, 'date': date, 'amount': amount, 'sender': sender,
    }


def _make_participant(event_id, reg_id, member_id, guest_name, status, fee):
    return {
        'event_id': event_id, 'reg_id': reg_id, 'member_id': member_id,
        'guest_name': guest_name, 'status': status, 'fee': fee,
    }


def _make_event(event_id, name, date, capacity, fee_member, fee_guest, deadline):
    return {
        'event_id': event_id, 'name': name, 'date': date, 'capacity': capacity,
        'fee_member': fee_member, 'fee_guest': fee_guest, 'deadline': deadline,
    }


CONFIG = {
    'year': 2026, 'today': '2026-12-15', 'fees': {}, 'family_cap': 260,
    'due_date': '2026-03-31', 'collection_date': '2027-01-15',
    'creditor': {}, 'return_fee': 5, 'reminder_fees': {},
}


def _run(args):
    open_items = args.get('open_items', [])
    allocations = args.get('allocations', [])
    credits_list = args.get('credits_list', [])
    expenses = args.get('expenses', [])
    opening_balances = args.get('opening_balances', [])
    open_items_prev = args.get('open_items_prev', [])
    credits_prev = args.get('credits_prev', [])
    members = args.get('members', [])
    returns = args.get('returns', [])
    unmatched_list = args.get('unmatched_list', [])
    events = args.get('events', [])
    reminders = args.get('reminders', [])
    participants = args.get('participants', [])
    donations = args.get('donations', [])
    tmpdir = tempfile.mkdtemp()
    try:
        journal, trial_balance, closing = create_journal(
            open_items, allocations, credits_list, expenses,
            opening_balances, open_items_prev, credits_prev,
            members, CONFIG, returns, unmatched_list, events,
            reminders, tmpdir, participants=participants, donations=donations
        )
        return journal, trial_balance, closing
    finally:
        shutil.rmtree(tmpdir)


class TestR50ChartOfAccounts(TestCase):
    def test_trial_balance_format(self):
        args = {'open_items': [_make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.00)]}
        journal, trial_balance, closing = _run(args)
        self.assertIsInstance(trial_balance, list)
        self.assertGreater(len(trial_balance), 0)
        for tb in trial_balance:
            self.assertIn('account', tb.__dict__)
            self.assertIn('debit', tb.__dict__)
            self.assertIn('credit', tb.__dict__)
            self.assertIn('balance', tb.__dict__)

    def test_closing_format(self):
        journal, trial_balance, closing = _run({})
        self.assertEqual(closing.year, 2026)
        self.assertIn('income', closing.__dict__)
        self.assertIn('expenses', closing.__dict__)
        self.assertIn('result', closing.__dict__)
        self.assertIn('balances', closing.__dict__)


class TestR51JournalEntries(TestCase):
    def test_entry_1_opening_balance_positive(self):
        args = {'opening_balances': [{'account': '1020', 'balance': '5000.00'}]}
        journal, _, _ = _run(args)
        entries = [e for e in journal if e.text == 'Opening balance' and e.debit == '1020']
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].credit, '9100')
        self.assertEqual(entries[0].amount, 5000.00)
        self.assertEqual(entries[0].date, '2026-01-01')

    def test_entry_1_opening_balance_negative(self):
        args = {'opening_balances': [{'account': '2000', 'balance': '-300.00'}]}
        journal, _, _ = _run(args)
        entries = [e for e in journal if e.text == 'Opening balance' and e.credit == '2000']
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].debit, '9100')
        self.assertEqual(entries[0].amount, 300.00)
        self.assertEqual(entries[0].date, '2026-01-01')

    def test_entry_2_fee(self):
        args = {'open_items': [_make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.00)]}
        journal, _, _ = _run(args)
        entries = [e for e in journal if 'Fee 2026 M0001' in e.text]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].debit, '1100')
        self.assertEqual(entries[0].credit, '3000')
        self.assertEqual(entries[0].amount, 120.00)
        self.assertEqual(entries[0].date, '2026-01-01')

    def test_entry_3_reminder_fee(self):
        args = {'open_items': [_make_openitem('M0001', 2026, 'reminder_fee', '2026-12-01', 10.00)]}
        journal, _, _ = _run(args)
        entries = [e for e in journal if 'Reminder fee M0001' in e.text]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].debit, '1100')
        self.assertEqual(entries[0].credit, '3100')
        self.assertEqual(entries[0].amount, 10.00)

    def test_entry_3_return_fee(self):
        args = {'open_items': [_make_openitem('M0001', 2026, 'return_fee', '2026-12-01', 5.00)]}
        journal, _, _ = _run(args)
        entries = [e for e in journal if 'Return fee M0001' in e.text]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].debit, '1100')
        self.assertEqual(entries[0].credit, '3100')
        self.assertEqual(entries[0].amount, 5.00)

    def test_entry_4_event_fee(self):
        args = {'open_items': [_make_openitem('M0001', 2026, 'event', '2026-06-15', 35.00, event_id='E01')]}
        journal, _, _ = _run(args)
        entries = [e for e in journal if 'Event E01 M0001' in e.text]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].debit, '1100')
        self.assertEqual(entries[0].credit, '3200')
        self.assertEqual(entries[0].amount, 35.00)

    def test_entry_5_payment(self):
        args = {'allocations': [_make_allocation('B001', '2026-06-15', 'M0001', 'R-40', 2026, 'fee', 120.00)]}
        journal, _, _ = _run(args)
        entries = [e for e in journal if 'Payment B001' in e.text]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].debit, '1020')
        self.assertEqual(entries[0].credit, '1100')
        self.assertEqual(entries[0].amount, 120.00)

    def test_entry_6_credit(self):
        args = {'allocations': [_make_allocation('B001', '2026-06-15', 'M0001', 'R-40', 2026, 'credit', 50.00)]}
        journal, _, _ = _run(args)
        entries = [e for e in journal if 'Credit B001' in e.text]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].debit, '1020')
        self.assertEqual(entries[0].credit, '2000')
        self.assertEqual(entries[0].amount, 50.00)

    def test_entry_7_credit_used(self):
        args = {'allocations': [_make_allocation('', '2026-01-01', 'M0001', 'R-47', 2026, 'fee', 30.00)]}
        journal, _, _ = _run(args)
        entries = [e for e in journal if 'Credit used M0001' in e.text]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].debit, '2000')
        self.assertEqual(entries[0].credit, '1100')
        self.assertEqual(entries[0].amount, 30.00)

    def test_entry_8_unassigned(self):
        args = {'unmatched_list': [_make_unmatched('B001', '2026-06-15', 100.00, 'John Doe', 'no match')]}
        journal, _, _ = _run(args)
        entries = [e for e in journal if 'Unassigned B001' in e.text]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].debit, '1020')
        self.assertEqual(entries[0].credit, '2100')
        self.assertEqual(entries[0].amount, 100.00)

    def test_entry_8_donation(self):
        args = {'donations': [_make_donation('B001', '2026-06-15', 50.00, 'Donor')]}
        journal, _, _ = _run(args)
        entries = [e for e in journal if 'Donation B001' in e.text]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].debit, '1020')
        self.assertEqual(entries[0].credit, '3300')
        self.assertEqual(entries[0].amount, 50.00)

    def test_entry_9_return(self):
        args = {'allocations': [_make_allocation('B002', '2026-06-15', 'M0001', 'R-48', 2026, 'fee', -120.00)]}
        journal, _, _ = _run(args)
        entries = [e for e in journal if 'Return B002' in e.text]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].debit, '1100')
        self.assertEqual(entries[0].credit, '1020')
        self.assertEqual(entries[0].amount, 120.00)

    def test_entry_10_expense(self):
        args = {'expenses': [_make_expense('R001', '2026-06-15', '4100', 100.00, 'Drinks', 'bank')]}
        journal, _, _ = _run(args)
        entries = [e for e in journal if 'Receipt R001 Drinks' in e.text]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].debit, '4100')
        self.assertEqual(entries[0].credit, '1020')
        self.assertEqual(entries[0].amount, 100.00)

    def test_entry_10_expense_cash(self):
        args = {'expenses': [_make_expense('R002', '2026-06-15', '4200', 50.00, 'Balls', 'cash')]}
        journal, _, _ = _run(args)
        entries = [e for e in journal if 'Receipt R002 Balls' in e.text]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].debit, '4200')
        self.assertEqual(entries[0].credit, '1000')
        self.assertEqual(entries[0].amount, 50.00)

    def test_entry_11_guest_event_fee(self):
        args = {
            'events': [_make_event('E01', 'Summer Party', '2026-07-15', 50, 35, 50, '2026-07-01')],
            'participants': [_make_participant('E01', 'G001', '', 'Guest One', 'place', 50.00)],
        }
        journal, _, _ = _run(args)
        entries = [e for e in journal if 'Event E01 guest G001' in e.text]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].debit, '1000')
        self.assertEqual(entries[0].credit, '3200')
        self.assertEqual(entries[0].amount, 50.00)

    def test_entry_zero_amount_excluded(self):
        args = {'open_items': [_make_openitem('M0001', 2026, 'fee', '2026-01-01', 0.00)]}
        journal, _, _ = _run(args)
        entries = [e for e in journal if 'Fee 2026 M0001' in e.text]
        self.assertEqual(len(entries), 0)


class TestF30JournalCSV(TestCase):
    def test_journal_sorting(self):
        args = {
            'open_items': [
                _make_openitem('M0002', 2026, 'fee', '2026-01-01', 120.00),
                _make_openitem('M0001', 2026, 'fee', '2026-01-01', 80.00),
            ]
        }
        journal, _, _ = _run(args)
        fee_entries = [e for e in journal if 'Fee 2026' in e.text]
        self.assertEqual(len(fee_entries), 2)
        self.assertEqual(fee_entries[0].text, 'Fee 2026 M0001')
        self.assertEqual(fee_entries[1].text, 'Fee 2026 M0002')

    def test_entry_id_ordering(self):
        args = {'open_items': [_make_openitem('M0001', 2026, 'fee', '2026-01-01', 100.00)]}
        journal, _, _ = _run(args)
        self.assertEqual(journal[0].entry_id, 1)
        for i in range(1, len(journal)):
            self.assertEqual(journal[i].entry_id, i + 1)


class TestF31TrialBalance(TestCase):
    def test_trial_balance_ascending_by_account(self):
        args = {
            'expenses': [
                _make_expense('R001', '2026-06-15', '4500', 100.00, 'Test', 'bank'),
                _make_expense('R002', '2026-06-15', '4000', 200.00, 'Test2', 'cash'),
            ],
            'opening_balances': [{'account': '1020', 'balance': '500.00'}],
        }
        journal, trial_balance, _ = _run(args)
        accounts = [tb.account for tb in trial_balance]
        self.assertEqual(accounts, sorted(accounts))

    def test_trial_balance_calculation(self):
        args = {
            'expenses': [_make_expense('R001', '2026-06-15', '4000', 100.00, 'Test', 'bank')],
            'opening_balances': [{'account': '1020', 'balance': '500.00'}],
        }
        journal, trial_balance, _ = _run(args)
        for tb in trial_balance:
            expected_balance = float(tb.debit) - float(tb.credit)
            self.assertAlmostEqual(float(tb.balance), expected_balance, places=2)


class TestF32Closing(TestCase):
    def test_closing_income_calculation(self):
        args = {
            'open_items': [
                _make_openitem('M0001', 2026, 'fee', '2026-01-01', 100.00),
                _make_openitem('M0002', 2026, 'fee', '2026-01-01', 200.00),
            ]
        }
        journal, _, closing = _run(args)
        self.assertAlmostEqual(closing.income, 300.00, places=2)

    def test_closing_expenses_calculation(self):
        args = {
            'expenses': [
                _make_expense('R001', '2026-06-15', '4000', 100.00, 'Test', 'bank'),
                _make_expense('R002', '2026-06-15', '4100', 200.00, 'Test2', 'bank'),
            ]
        }
        journal, _, closing = _run(args)
        self.assertAlmostEqual(closing.expenses, 300.00, places=2)

    def test_closing_result(self):
        args = {
            'open_items': [_make_openitem('M0001', 2026, 'fee', '2026-01-01', 500.00)],
            'expenses': [_make_expense('R001', '2026-06-15', '4000', 200.00, 'Test', 'bank')],
        }
        journal, _, closing = _run(args)
        self.assertAlmostEqual(closing.result, 300.00, places=2)

    def test_closing_balances(self):
        args = {
            'opening_balances': [
                {'account': '1000', 'balance': '100.00'},
                {'account': '1020', 'balance': '500.00'},
                {'account': '1100', 'balance': '200.00'},
                {'account': '2000', 'balance': '50.00'},
                {'account': '2100', 'balance': '30.00'},
            ]
        }
        journal, _, closing = _run(args)
        self.assertIn('1000', closing.balances)
        self.assertIn('1020', closing.balances)
        self.assertIn('1100', closing.balances)
        self.assertIn('2000', closing.balances)
        self.assertIn('2100', closing.balances)

    def test_closing_balances_zero_if_not_in_journal(self):
        journal, _, closing = _run({})
        for acct in ['1000', '1020', '1100', '2000', '2100']:
            self.assertEqual(closing.balances[acct], 0)


class TestIntegration(TestCase):
    def test_full_journal_creation(self):
        args = {
            'open_items': [
                _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.00),
                _make_openitem('M0002', 2026, 'fee', '2026-01-01', 80.00),
                _make_openitem('M0001', 2026, 'event', '2026-06-15', 35.00, event_id='E01'),
            ],
            'allocations': [
                _make_allocation('B001', '2026-06-15', 'M0001', 'R-40', 2026, 'fee', 120.00),
                _make_allocation('B002', '2026-06-16', 'M0002', 'R-40', 2026, 'fee', 80.00),
            ],
            'expenses': [_make_expense('R001', '2026-07-01', '4100', 100.00, 'Drinks', 'bank')],
            'opening_balances': [{'account': '1020', 'balance': '1000.00'}],
            'unmatched_list': [_make_unmatched('B003', '2026-07-01', 50.00, 'Unknown', 'no ref')],
            'events': [_make_event('E01', 'Party', '2026-06-15', 50, 35, 50, '2026-06-01')],
            'participants': [_make_participant('E01', 'G001', '', 'Guest One', 'place', 50.00)],
            'donations': [_make_donation('B004', '2026-07-01', 75.00, 'Donor')],
        }
        journal, trial_balance, closing = _run(args)
        self.assertGreater(len(journal), 0)
        self.assertGreater(len(trial_balance), 0)
        self.assertEqual(closing.year, 2026)


def run_tests():
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestR50ChartOfAccounts))
    suite.addTests(loader.loadTestsFromTestCase(TestR51JournalEntries))
    suite.addTests(loader.loadTestsFromTestCase(TestF30JournalCSV))
    suite.addTests(loader.loadTestsFromTestCase(TestF31TrialBalance))
    suite.addTests(loader.loadTestsFromTestCase(TestF32Closing))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


if __name__ == '__main__':
    run_tests()
