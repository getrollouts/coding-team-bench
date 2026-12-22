#!/usr/bin/env python3
"""Tests for the owed.csv output."""

import sys
import subprocess
from pathlib import Path


def test_run_sh_executes():
    """run.sh should execute without error on example files."""
    import shutil
    out_dir = Path("/tmp/test_owed_output")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()
    
    result = subprocess.run(
        ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", str(out_dir)],
        capture_output=True, text=True, timeout=30
    )
    assert result.returncode == 0, f"run.sh failed with rc={result.returncode}: {result.stderr[:500]}"


def test_owed_csv_exists():
    """owed.csv should exist in the output directory."""
    import shutil
    out_dir = Path("/tmp/test_owed_output2")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()
    
    result = subprocess.run(
        ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", str(out_dir)],
        capture_output=True, text=True, timeout=30
    )
    assert result.returncode == 0, f"run.sh failed: {result.stderr[:500]}"
    
    owed_path = out_dir / "owed.csv"
    assert owed_path.exists(), "owed.csv not found in output directory"


def test_owed_csv_header():
    """owed.csv should have exactly two columns: member_id and amount."""
    import shutil
    out_dir = Path("/tmp/test_owed_output3")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()
    
    subprocess.run(
        ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", str(out_dir)],
        capture_output=True, text=True, timeout=30
    )
    
    owed_path = out_dir / "owed.csv"
    lines = owed_path.read_text().strip().split("\n")
    header = lines[0]
    assert header == "member_id,amount", f"Expected 'member_id,amount', got '{header}'"


def test_owed_csv_expected_content():
    """Check the expected content of owed.csv from SPEC.md section 7.5."""
    import shutil
    out_dir = Path("/tmp/test_owed_output4")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()
    
    subprocess.run(
        ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", str(out_dir)],
        capture_output=True, text=True, timeout=30
    )
    
    owed_path = out_dir / "owed.csv"
    content = owed_path.read_text()
    
    expected = """member_id,amount
M013,120.00
M014,20.00
M016,60.00
M017,60.00
M020,22.50
M021,22.50
M022,15.00
"""
    assert content == expected, f"Expected:\n{expected}\n\nGot:\n{content}"


def test_owed_csv_no_honorary_members():
    """Honorary members should not appear in owed.csv."""
    import shutil
    out_dir = Path("/tmp/test_owed_output5")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()
    
    subprocess.run(
        ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", str(out_dir)],
        capture_output=True, text=True, timeout=30
    )
    
    owed_path = out_dir / "owed.csv"
    content = owed_path.read_text()
    
    # M008 is Ruth Brunner (honorary), M023 is Hans Fischer (honorary)
    assert "M008" not in content, "Honorary member M008 should not be in owed.csv"
    assert "M023" not in content, "Honorary member M023 should not be in owed.csv"


def test_owed_csv_no_paid_members():
    """Members who paid in full should not appear in owed.csv."""
    import shutil
    out_dir = Path("/tmp/test_owed_output6")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()
    
    subprocess.run(
        ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", str(out_dir)],
        capture_output=True, text=True, timeout=30
    )
    
    owed_path = out_dir / "owed.csv"
    content = owed_path.read_text()
    
    # M001-M004 (F01) all paid, M005 paid, M006 paid, M007 paid
    # M009-M010 (F02) paid, M011 paid, M012 paid, M015 paid, M019 paid, M024 paid
    paid_members = ["M001", "M002", "M003", "M004", "M005", "M006", "M007", "M009", "M010", "M011", "M012", "M015", "M019", "M024"]
    for mid in paid_members:
        assert mid not in content, f"Paid member {mid} should not be in owed.csv"


def test_owed_csv_f3_members_present():
    """F03 members (Zimmermann) should appear with proportional amounts."""
    import shutil
    out_dir = Path("/tmp/test_owed_output7")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()
    
    subprocess.run(
        ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", str(out_dir)],
        capture_output=True, text=True, timeout=30
    )
    
    owed_path = out_dir / "owed.csv"
    content = owed_path.read_text()
    
    # F03 members should have proportional amounts
    assert "M020,22.50" in content, "M020 should owe 22.50"
    assert "M021,22.50" in content, "M021 should owe 22.50"
    assert "M022,15.00" in content, "M022 should owe 15.00"


def test_owed_csv_stefan_muller():
    """M013 Stefan Muller should owe 120 (no payments)."""
    import shutil
    out_dir = Path("/tmp/test_owed_output8")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()
    
    subprocess.run(
        ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", str(out_dir)],
        capture_output=True, text=True, timeout=30
    )
    
    owed_path = out_dir / "owed.csv"
    content = owed_path.read_text()
    
    assert "M013,120.00" in content, "M013 should owe 120.00"


def test_owed_csv_fabienne_schmid():
    """M014 Fabienne Schmid should owe 20 (fee 80, paid 60)."""
    import shutil
    out_dir = Path("/tmp/test_owed_output9")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()
    
    subprocess.run(
        ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", str(out_dir)],
        capture_output=True, text=True, timeout=30
    )
    
    owed_path = out_dir / "owed.csv"
    content = owed_path.read_text()
    
    assert "M014,20.00" in content, "M014 should owe 20.00"


def test_owed_csv_mia_weber():
    """M016 Mia Weber should owe 60 (no payments)."""
    import shutil
    out_dir = Path("/tmp/test_owed_output10")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()
    
    subprocess.run(
        ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", str(out_dir)],
        capture_output=True, text=True, timeout=30
    )
    
    owed_path = out_dir / "owed.csv"
    content = owed_path.read_text()
    
    assert "M016,60.00" in content, "M016 should owe 60.00"


def test_owed_csv_daniel_graf():
    """M017 Daniel Graf should owe 60 (half fee, no payments)."""
    import shutil
    out_dir = Path("/tmp/test_owed_output11")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()
    
    subprocess.run(
        ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", str(out_dir)],
        capture_output=True, text=True, timeout=30
    )
    
    owed_path = out_dir / "owed.csv"
    content = owed_path.read_text()
    
    assert "M017,60.00" in content, "M017 should owe 60.00"


def test_owed_csv_total_count():
    """owed.csv should have exactly 7 members listed."""
    import shutil
    out_dir = Path("/tmp/test_owed_output12")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()
    
    subprocess.run(
        ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", str(out_dir)],
        capture_output=True, text=True, timeout=30
    )
    
    owed_path = out_dir / "owed.csv"
    lines = owed_path.read_text().strip().split("\n")
    # 1 header + 7 data rows
    assert len(lines) == 8, f"Expected 8 lines (1 header + 7 data), got {len(lines)}"


def test_owed_csv_sorted_by_member_id():
    """owed.csv should be sorted by member_id."""
    import shutil
    out_dir = Path("/tmp/test_owed_output13")
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir()
    
    subprocess.run(
        ["bash", "run.sh", "examples/members.csv", "examples/bank.csv", str(out_dir)],
        capture_output=True, text=True, timeout=30
    )
    
    owed_path = out_dir / "owed.csv"
    lines = owed_path.read_text().strip().split("\n")
    member_ids = [line.split(",")[0] for line in lines[1:]]
    assert member_ids == sorted(member_ids), f"Member IDs not sorted: {member_ids}"
