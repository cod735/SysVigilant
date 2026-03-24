import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from intelligence.severity import get_severity

def test_critical_path():
    assert get_severity("/etc/passwd", "MODIFIED") == "CRITICAL"
    assert get_severity("/bin/bash", "MODIFIED") == "CRITICAL"
    assert get_severity("/usr/bin/python3", "MODIFIED") == "CRITICAL"
    print("✅ CRITICAL paths work")

def test_high_path():
    assert get_severity("/var/log/auth.log", "MODIFIED") == "HIGH"
    print("✅ HIGH paths work")

def test_high_deleted():
    assert get_severity("/var/log/auth.log", "DELETED") == "CRITICAL"
    print("✅ deleted log = CRITICAL works")

def test_medium_path():
    assert get_severity("/home/user/file.txt", "MODIFIED") == "MEDIUM"
    print("✅ MEDIUM paths work")

def test_low_created():
    assert get_severity("/tmp/somefile.sh", "CREATED") == "LOW"
    print("✅ LOW created works")

def test_unknown_path():
    sev = get_severity("/some/random/path.txt", "MODIFIED")
    assert sev in ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    print(f"✅ unknown path returns valid severity — {sev}")

if __name__ == "__main__":
    test_critical_path()
    test_high_path()
    test_high_deleted()
    test_medium_path()
    test_low_created()
    test_unknown_path()
    print("\n✅ All severity tests passed")