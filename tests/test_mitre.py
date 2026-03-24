import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from intelligence.mitre import get_mitre_tag

def test_passwd_modified():
    tag = get_mitre_tag("/etc/passwd", "MODIFIED")
    assert tag["id"] == "T1136"
    assert tag["name"] == "Create Account"
    print("✅ /etc/passwd -> T1136 works")

def test_bin_modified():
    tag = get_mitre_tag("/bin/bash", "MODIFIED")
    assert tag["id"] == "T1574"
    print("✅ /bin modified -> T1574 works")

def test_log_deleted():
    tag = get_mitre_tag("/var/log/auth.log", "DELETED")
    assert tag["id"] == "T1070"
    assert tag["name"] == "Indicator Removal"
    print("✅ /var/log deleted -> T1070 works")

def test_ssh_key():
    tag = get_mitre_tag("/root/.ssh/authorized_keys", "CREATED")
    assert tag["id"] == "T1098"
    print("✅ SSH key -> T1098 works")

def test_tmp_created():
    tag = get_mitre_tag("/tmp/malware.sh", "CREATED")
    assert tag["id"] == "T1059"
    print("✅ /tmp created -> T1059 works")

def test_default_fallback():
    tag = get_mitre_tag("/some/unknown/path.txt", "MODIFIED")
    assert tag["id"] == "T1565"
    print("✅ default fallback T1565 works")

def test_returns_dict():
    tag = get_mitre_tag("/etc/passwd", "MODIFIED")
    assert "id" in tag
    assert "name" in tag
    print("✅ returns proper dict structure")

if __name__ == "__main__":
    test_passwd_modified()
    test_bin_modified()
    test_log_deleted()
    test_ssh_key()
    test_tmp_created()
    test_default_fallback()
    test_returns_dict()
    print("\n✅ All MITRE tests passed")