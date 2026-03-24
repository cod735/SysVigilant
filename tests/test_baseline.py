import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db import initialize_db, drop_all_tables
from database.baseline_db import (
    insert_file, get_all, get_file,
    update_hash, delete_file, get_total_count, clear_all
)

def setup():
    drop_all_tables()
    initialize_db()
    print("✅ Database reset for testing")

def test_insert_and_get():
    insert_file("/test/file.py", "abc123hash", 1024, "root")
    entry = get_file("/test/file.py")
    assert entry is not None
    assert entry["hash"] == "abc123hash"
    assert entry["owner"] == "root"
    print("✅ insert and get works")

def test_update_hash():
    update_hash("/test/file.py", "newhash456", 2048)
    entry = get_file("/test/file.py")
    assert entry["hash"] == "newhash456"
    print("✅ update hash works")

def test_count():
    count = get_total_count()
    assert count >= 1
    print(f"✅ count works — {count} files")

def test_get_all():
    entries = get_all()
    assert isinstance(entries, list)
    assert len(entries) >= 1
    print(f"✅ get_all works — {len(entries)} entries")

def test_delete():
    delete_file("/test/file.py")
    entry = get_file("/test/file.py")
    assert entry is None
    print("✅ delete works")

def test_clear_all():
    insert_file("/test/a.py", "hash1", 100, "user")
    insert_file("/test/b.py", "hash2", 200, "user")
    clear_all()
    assert get_total_count() == 0
    print("✅ clear_all works")

if __name__ == "__main__":
    setup()
    test_insert_and_get()
    test_update_hash()
    test_count()
    test_get_all()
    test_delete()
    test_clear_all()
    print("\n✅ All baseline tests passed")