import os
import tempfile

from backup import backup_file, latest_backup, list_backups


def _make_file(dirpath, name, content):
    p = os.path.join(dirpath, name)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)
    return p


def test_backup_creates_dir_and_copies():
    with tempfile.TemporaryDirectory() as tmp:
        src = _make_file(tmp, "app.conf", "a=1")
        bdir = os.path.join(tmp, "backups")
        dest = backup_file(src, bdir)
        assert dest == os.path.join(bdir, "app.conf.bak.1")
        with open(dest, encoding="utf-8") as f:
            assert f.read() == "a=1"


def test_backup_numbers_increase():
    with tempfile.TemporaryDirectory() as tmp:
        src = _make_file(tmp, "app.conf", "x")
        bdir = os.path.join(tmp, "backups")
        backup_file(src, bdir)
        second = backup_file(src, bdir)
        assert os.path.basename(second) == "app.conf.bak.2"


def test_backups_sorted_numerically():
    with tempfile.TemporaryDirectory() as tmp:
        src = _make_file(tmp, "app.conf", "x")
        bdir = os.path.join(tmp, "backups")
        for _ in range(11):
            backup_file(src, bdir)
        names = [os.path.basename(p) for p in list_backups("app.conf", bdir)]
        assert names[-1] == "app.conf.bak.11"
        assert names[1] == "app.conf.bak.2"
        assert os.path.basename(latest_backup("app.conf", bdir)) == "app.conf.bak.11"


def test_latest_backup_none():
    with tempfile.TemporaryDirectory() as tmp:
        assert latest_backup("nothing.conf", os.path.join(tmp, "nope")) is None
