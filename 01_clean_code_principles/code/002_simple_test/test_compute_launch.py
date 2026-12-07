from compute_launch import days_until_launch


def test_days_until_launch_4() -> None:
    """Test that a launch four days ahead returns 4."""
    assert days_until_launch(22, 26) == 4


def test_days_until_launch_0() -> None:
    """Test that launching on the current day returns 0."""
    assert days_until_launch(253, 253) == 0


def test_days_until_launch_0_negative() -> None:
    """Test that a launch day already in the past returns 0, not a negative value."""
    assert days_until_launch(83, 64) == 0


def test_days_until_launch_1() -> None:
    """Test that a launch one day ahead returns 1."""
    assert days_until_launch(9, 10) == 1
