import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.hasher import compute_hash, hash_changed, get_file_size, get_file_owner

def test_compute_hash():
    h = compute_hash("config.py")
    assert h is not None
    assert len(h) == 64
    print("✅ compute_hash works")

def test_hash_is_consistent():
    h1 = compute_hash("config.py")
    h2 = compute_hash("config.py")
    assert h1 == h2
    print("✅ hash is consistent")

def test_hash_changed():
    h = compute_hash("config.py")
    assert hash_changed("config.py", "wronghash123") == True
    assert hash_changed("config.py", h) == False
    print("✅ hash_changed works")

def test_nonexistent_file():
    h = compute_hash("/nonexistent/file.txt")
    assert h is None
    print("✅ nonexistent file returns None")

def test_file_size():
    size = get_file_size("config.py")
    assert size > 0
    print(f"✅ file size works — {size} bytes")

def test_file_owner():
    owner = get_file_owner("config.py")
    assert owner != ""
    print(f"✅ file owner works — {owner}")

if __name__ == "__main__":
    test_compute_hash()
    test_hash_is_consistent()
    test_hash_changed()
    test_nonexistent_file()
    test_file_size()
    test_file_owner()
    print("\n✅ All hasher tests passed")