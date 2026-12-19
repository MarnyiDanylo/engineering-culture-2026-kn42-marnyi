from app.archive import RecentWindow


def test_window_rotation_does_not_raise_zero_division():
    win = RecentWindow()
    win._started -= 1000

    results = [win.observe(count) for count in range(1, 10)]

    assert results[2] is not None
    assert results[5] is not None
    assert results[8] is not None
