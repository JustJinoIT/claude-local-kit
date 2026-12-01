"""설정 파일 백업 도구. 백업 이름: <원본파일명>.bak.<번호>"""
import os
import shutil


def backup_file(path, backup_dir):
    """path를 backup_dir에 다음 번호로 복사하고 백업 경로를 돌려준다.

    backup_dir이 없으면 만든다. 번호는 1부터.
    """
    name = path.split("/")[-1]
    number = len(list_backups(name, backup_dir)) + 1
    dest = backup_dir + name + ".bak." + str(number)
    shutil.copy2(path, dest)
    return dest


def list_backups(name, backup_dir):
    """name의 백업 파일 경로 목록을 번호 순으로 돌려준다."""
    if not os.path.isdir(backup_dir):
        return []
    prefix = name + ".bak."
    found = [f for f in os.listdir(backup_dir) if f.startswith(prefix)]
    found.sort()
    return [os.path.join(backup_dir, f) for f in found]


def latest_backup(name, backup_dir):
    backups = list_backups(name, backup_dir)
    return backups[-1] if backups else None
