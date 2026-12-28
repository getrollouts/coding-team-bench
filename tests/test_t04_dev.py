"""Development tests for the audit module (T04)."""
import os
import tempfile
from src.audit import write_audit
from src.data_types import AuditLine


def test_write_audit_basic():
    """Test basic audit line writing."""
    audit_lines = [
        AuditLine(date='2026-02-05', change_id='6', member_id='M4587', 
                  field='iban', old_value='CH0865749336302439342', 
                  new_value='CH6941055994467897811'),
    ]
    with tempfile.TemporaryDirectory() as tmpdir:
        write_audit(audit_lines, tmpdir)
        path = os.path.join(tmpdir, 'audit.csv')
        assert os.path.exists(path)
        with open(path, 'r') as f:
            content = f.read()
        lines = content.strip().split('\n')
        assert lines[0] == 'date,change_id,member_id,field,old_value,new_value'
        assert len(lines) == 2


def test_write_audit_empty():
    """Test writing empty audit log."""
    with tempfile.TemporaryDirectory() as tmpdir:
        write_audit([], tmpdir)
        path = os.path.join(tmpdir, 'audit.csv')
        assert os.path.exists(path)
        with open(path, 'r') as f:
            content = f.read()
        lines = content.strip().split('\n')
        assert lines[0] == 'date,change_id,member_id,field,old_value,new_value'
        assert len(lines) == 1


def test_write_audit_deletion():
    """Test audit line for deletion (R-91)."""
    audit_lines = [
        AuditLine(date='2026-03-19', change_id='R001', member_id='M3551', 
                  field='*', old_value='', new_value='deleted'),
    ]
    with tempfile.TemporaryDirectory() as tmpdir:
        write_audit(audit_lines, tmpdir)
        path = os.path.join(tmpdir, 'audit.csv')
        with open(path, 'r') as f:
            content = f.read()
        lines = content.strip().split('\n')
        assert len(lines) == 2
        parts = lines[1].split(',')
        assert parts[3] == '*'
        assert parts[4] == ''
        assert parts[5] == 'deleted'


def test_write_audit_multiple_lines():
    """Test writing multiple audit lines."""
    audit_lines = [
        AuditLine(date='2026-02-05', change_id='6', member_id='M4587', 
                  field='iban', old_value='CH0865749336302439342', 
                  new_value='CH6941055994467897811'),
        AuditLine(date='2026-02-08', change_id='11', member_id='M0917', 
                  field='email', old_value='chloe.boesch69@example.ch', 
                  new_value=''),
        AuditLine(date='2026-03-28', change_id='12', member_id='M0438', 
                  field='status', old_value='regular', 
                  new_value='pensioner'),
    ]
    with tempfile.TemporaryDirectory() as tmpdir:
        write_audit(audit_lines, tmpdir)
        path = os.path.join(tmpdir, 'audit.csv')
        with open(path, 'r') as f:
            content = f.read()
        lines = content.strip().split('\n')
        assert len(lines) == 4  # header + 3 rows
