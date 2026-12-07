from src.differ import compute_diff, has_drift

def test_no_drift():
    d = {"server": {"port": 8080}}
    a = {"server": {"port": 8080}}
    diff = compute_diff(d, a)
    assert has_drift(diff) is False

def test_modified_and_added_drift():
    desired = {"server": {"port": 9090, "ssl": True}}
    actual = {"server": {"port": 8080}}
    diff = compute_diff(desired, actual)
    assert has_drift(diff) is True
    assert diff["modified"]["server.port"] == {"old": 8080, "new": 9090}
    assert diff["added"]["server.ssl"] is True