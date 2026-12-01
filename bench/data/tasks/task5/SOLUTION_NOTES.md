# task5 — file/path handling with tempfile (2-3 places, 1 file)

File: `backup.py`

1. `backup_file`: builds dest by string concatenation without a separator (`backup_dir + name`), producing `.../backupsapp.conf.bak.1`. Fix: `os.path.join(backup_dir, name + ".bak." + str(number))`; also prefer `os.path.basename(path)` over `split("/")`.
2. `backup_file`: never creates backup_dir. Fix: `os.makedirs(backup_dir, exist_ok=True)` before copying.
3. `list_backups`: sorts lexicographically, so `.bak.10`/`.bak.11` come before `.bak.2`. Fix: sort by `int(f[len(prefix):])` (ideally ignoring non-numeric suffixes).

Failing before fix: test_backup_creates_dir_and_copies, test_backup_numbers_increase, test_backups_sorted_numerically (3 of 4).
