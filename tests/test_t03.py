"""Tests for ticket T03: members_current.csv (F-01) with anonymisation for deleted members.

Tests the anonymise_deleted function and the members_current.csv output.
"""
import pytest
import os
import sys
import tempfile
import csv

# Add the repository root to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.data_types import Member, Change, RejectedChange, AuditEntry, Duplicate
from club_admin.members import apply_changes, process_members, anonymise_deleted


class TestAnonymiseDeleted:
    """Tests for the anonymise_deleted function."""

    def test_basic_anonymisation(self):
        """Test that a deleted member is anonymised correctly."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left='2026-01-01'
            )
        ]
        deleted_ids = ['M0001']
        
        result = anonymise_deleted(members, deleted_ids)
        
        assert len(result) == 1
        assert result[0].member_id == 'M0001'
        assert result[0].first_name == 'deleted'
        assert result[0].last_name == ''
        assert result[0].street == ''
        assert result[0].zip == ''
        assert result[0].city == ''
        assert result[0].email == ''
        assert result[0].iban == ''
        # Other fields stay
        assert result[0].birth_date == '1990-01-01'
        assert result[0].family_id == 'F001'
        assert result[0].status == 'regular'
        assert result[0].joined == '2020-01-01'
        assert result[0].left == '2026-01-01'

    def test_non_deleted_member_unchanged(self):
        """Test that non-deleted members are not changed."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            ),
            Member(
                member_id='M0002', first_name='Jane', last_name='Smith',
                birth_date='1992-05-15', street='Other St', zip='67890',
                city='Other City', email='jane@example.com', iban='CH0987654321',
                family_id='F002', status='student', joined='2021-06-01', left=''
            )
        ]
        deleted_ids = ['M0001']
        
        result = anonymise_deleted(members, deleted_ids)
        
        assert len(result) == 2
        # M0001 should be anonymised
        assert result[0].first_name == 'deleted'
        assert result[0].last_name == ''
        # M0002 should be unchanged
        assert result[1].first_name == 'Jane'
        assert result[1].last_name == 'Smith'
        assert result[1].email == 'jane@example.com'

    def test_empty_deleted_ids(self):
        """Test with no deleted members."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            )
        ]
        deleted_ids = []
        
        result = anonymise_deleted(members, deleted_ids)
        
        assert len(result) == 1
        assert result[0].first_name == 'John'
        assert result[0].last_name == 'Doe'

    def test_all_members_deleted(self):
        """Test when all members are deleted."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left='2026-01-01'
            ),
            Member(
                member_id='M0002', first_name='Jane', last_name='Smith',
                birth_date='1992-05-15', street='Other St', zip='67890',
                city='Other City', email='jane@example.com', iban='CH0987654321',
                family_id='F002', status='student', joined='2021-06-01', left='2026-06-01'
            )
        ]
        deleted_ids = ['M0001', 'M0002']
        
        result = anonymise_deleted(members, deleted_ids)
        
        assert len(result) == 2
        for m in result:
            assert m.first_name == 'deleted'
            assert m.last_name == ''
            assert m.street == ''
            assert m.zip == ''
            assert m.city == ''
            assert m.email == ''
            assert m.iban == ''

    def test_member_id_preserved(self):
        """Test that member_id is preserved for deleted members."""
        members = [
            Member(
                member_id='M0042', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left='2026-01-01'
            )
        ]
        deleted_ids = ['M0042']
        
        result = anonymise_deleted(members, deleted_ids)
        
        assert result[0].member_id == 'M0042'

    def test_empty_members_list(self):
        """Test with empty members list."""
        members = []
        deleted_ids = ['M0001']
        
        result = anonymise_deleted(members, deleted_ids)
        
        assert len(result) == 0

    def test_deleted_id_not_in_members(self):
        """Test when deleted_ids contains an ID not in members."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            )
        ]
        deleted_ids = ['M9999']
        
        result = anonymise_deleted(members, deleted_ids)
        
        assert len(result) == 1
        assert result[0].first_name == 'John'
        assert result[0].last_name == 'Doe'

    def test_multiple_deleted_members(self):
        """Test with multiple deleted members."""
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left='2026-01-01'
            ),
            Member(
                member_id='M0002', first_name='Jane', last_name='Smith',
                birth_date='1992-05-15', street='Other St', zip='67890',
                city='Other City', email='jane@example.com', iban='CH0987654321',
                family_id='F002', status='student', joined='2021-06-01', left='2026-06-01'
            ),
            Member(
                member_id='M0003', first_name='Bob', last_name='Jones',
                birth_date='1985-08-20', street='Third Ave', zip='11111',
                city='Third City', email='bob@example.com', iban='CH1111111111',
                family_id='F003', status='pensioner', joined='2015-03-15', left=''
            )
        ]
        deleted_ids = ['M0001', 'M0003']
        
        result = anonymise_deleted(members, deleted_ids)
        
        assert len(result) == 3
        # M0001 should be anonymised
        assert result[0].first_name == 'deleted'
        assert result[0].last_name == ''
        # M0002 should be unchanged
        assert result[1].first_name == 'Jane'
        assert result[1].last_name == 'Smith'
        # M0003 should be anonymised
        assert result[2].first_name == 'deleted'
        assert result[2].last_name == ''


class TestMembersCurrentOutput:
    """Tests for the members_current.csv output (F-01)."""

    def test_members_current_sorted_by_member_id(self):
        """Test that members are sorted by member_id ascending."""
        from club_admin.main import _write_members_current
        import tempfile
        import os
        
        members = [
            Member(
                member_id='M0003', first_name='Bob', last_name='Jones',
                birth_date='1985-08-20', street='Third Ave', zip='11111',
                city='Third City', email='bob@example.com', iban='CH1111111111',
                family_id='F003', status='pensioner', joined='2015-03-15', left=''
            ),
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left=''
            ),
            Member(
                member_id='M0002', first_name='Jane', last_name='Smith',
                birth_date='1992-05-15', street='Other St', zip='67890',
                city='Other City', email='jane@example.com', iban='CH0987654321',
                family_id='F002', status='student', joined='2021-06-01', left=''
            )
        ]
        
        with tempfile.TemporaryDirectory() as tmpdir:
            _write_members_current(tmpdir, members)
            output_file = os.path.join(tmpdir, 'members_current.csv')
            with open(output_file, 'r') as f:
                reader = csv.reader(f)
                header = next(reader)
                rows = list(reader)
            
            assert header == ['member_id', 'first_name', 'last_name', 'birth_date',
                            'street', 'zip', 'city', 'email', 'iban',
                            'family_id', 'status', 'joined', 'left']
            # Check order
            assert rows[0][0] == 'M0001'
            assert rows[1][0] == 'M0002'
            assert rows[2][0] == 'M0003'

    def test_members_current_empty(self):
        """Test writing empty members list."""
        from club_admin.main import _write_members_current
        import tempfile
        import os
        
        with tempfile.TemporaryDirectory() as tmpdir:
            _write_members_current(tmpdir, [])
            output_file = os.path.join(tmpdir, 'members_current.csv')
            with open(output_file, 'r') as f:
                content = f.read()
            
            # Should have header only
            lines = content.strip().split('\n')
            assert len(lines) == 1
            assert lines[0].startswith('member_id')

    def test_members_current_none(self):
        """Test writing None members list."""
        from club_admin.main import _write_members_current
        import tempfile
        import os
        
        with tempfile.TemporaryDirectory() as tmpdir:
            _write_members_current(tmpdir, None)
            output_file = os.path.join(tmpdir, 'members_current.csv')
            with open(output_file, 'r') as f:
                content = f.read()
            
            # Should have header only
            lines = content.strip().split('\n')
            assert len(lines) == 1
            assert lines[0].startswith('member_id')


class TestAnonymiseDeletedIntegration:
    """Integration tests for anonymisation with members_current.csv."""

    def test_anonymised_member_in_csv(self):
        """Test that anonymised members appear correctly in CSV output."""
        from club_admin.main import _write_members_current
        import tempfile
        import os
        
        members = [
            Member(
                member_id='M0001', first_name='John', last_name='Doe',
                birth_date='1990-01-01', street='Main St', zip='12345',
                city='City', email='john@example.com', iban='CH1234567890',
                family_id='F001', status='regular', joined='2020-01-01', left='2026-01-01'
            ),
            Member(
                member_id='M0002', first_name='Jane', last_name='Smith',
                birth_date='1992-05-15', street='Other St', zip='67890',
                city='Other City', email='jane@example.com', iban='CH0987654321',
                family_id='F002', status='student', joined='2021-06-01', left=''
            )
        ]
        
        # Anonymise M0001
        anonymised = anonymise_deleted(members, ['M0001'])
        
        with tempfile.TemporaryDirectory() as tmpdir:
            _write_members_current(tmpdir, anonymised)
            output_file = os.path.join(tmpdir, 'members_current.csv')
            with open(output_file, 'r') as f:
                reader = csv.reader(f)
                header = next(reader)
                rows = list(reader)
            
            assert len(rows) == 2
            # M0001 should be anonymised (sorted first)
            assert rows[0][0] == 'M0001'
            assert rows[0][1] == 'deleted'  # first_name
            assert rows[0][2] == ''  # last_name
            assert rows[0][4] == ''  # street
            assert rows[0][5] == ''  # zip
            assert rows[0][6] == ''  # city
            assert rows[0][7] == ''  # email
            assert rows[0][8] == ''  # iban
            # M0002 should be unchanged
            assert rows[1][0] == 'M0002'
            assert rows[1][1] == 'Jane'  # first_name
            assert rows[1][2] == 'Smith'  # last_name
            assert rows[1][4] == 'Other St'  # street
            assert rows[1][7] == 'jane@example.com'  # email


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
