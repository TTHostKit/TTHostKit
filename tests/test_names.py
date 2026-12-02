"""The database and the log were called tiktokwatch up to 2.1. They are renamed at the first start, and
nothing kept under the old name is lost sight of."""
from __future__ import annotations

import json
import os
import zipfile
from pathlib import Path

import pytest

from tthostkit import erase, paths, transfer
from tthostkit.app import open_database
from tthostkit.db import Database
from tthostkit.paths import DataPaths, adopt_names
from tthostkit.settings import Settings


def old_data(root: Path) -> Path:
    """A data folder as 2.1 left it: the database and the log under the old name."""
    root.mkdir(parents=True, exist_ok=True)
    db = Database(root / paths.OLD_DB_FILE)
    db.add_account("nova")
    db.close()
    (root / "Logs").mkdir()
    (root / "Logs" / paths.OLD_LOG_FILE).write_text("an old line\n", encoding="utf-8")
    return root


def test_a_new_data_folder_uses_the_new_names(tmp_path):
    dp = DataPaths(tmp_path)
    assert dp.db.name == "tthostkit.sqlite3" and dp.log_file.name == "tthostkit.log"
    assert adopt_names(dp) == [] and not list(tmp_path.iterdir())            # nothing to rename, nothing made


def test_the_old_database_and_log_are_renamed_with_their_side_files(tmp_path):
    root = old_data(tmp_path / "Data")
    for ext in ("-wal", "-shm"):
        Path(str(root / paths.OLD_DB_FILE) + ext).write_bytes(b"side" + ext.encode())
    dp = DataPaths(root)
    assert dp.db.name == paths.OLD_DB_FILE                                    # until it is renamed, the old file is the database
    done = adopt_names(dp)
    assert len(done) == 2 and dp.db == root / "tthostkit.sqlite3"
    assert sorted(f.name for f in root.iterdir() if f.is_file()) == ["tthostkit.sqlite3", "tthostkit.sqlite3-shm", "tthostkit.sqlite3-wal"]
    assert Path(str(dp.db) + "-wal").read_bytes() == b"side-wal"
    assert [f.name for f in (root / "Logs").iterdir()] == ["tthostkit.log"] and dp.log_file.read_text(encoding="utf-8") == "an old line\n"
    for ext in ("-wal", "-shm"):
        Path(str(dp.db) + ext).unlink()
    assert [a["handle"] for a in Database(dp.db).accounts()] == ["nova"]
    assert adopt_names(DataPaths(root)) == [] and DataPaths(root).db == dp.db  # the second start has nothing to do


def test_a_database_under_the_new_name_is_never_overwritten(tmp_path):
    root = old_data(tmp_path / "Data")
    new = Database(root / paths.DB_FILE)
    new.add_account("orion")
    new.close()
    dp = DataPaths(root)
    assert dp.db.name == paths.DB_FILE and not any("sqlite3" in line for line in adopt_names(dp))
    assert [a["handle"] for a in Database(dp.db).accounts()] == ["orion"]
    assert [a["handle"] for a in Database(root / paths.OLD_DB_FILE).accounts()] == ["nova"]   # the old file is left as it is


def test_when_the_rename_fails_the_app_goes_on_with_the_old_file(tmp_path, monkeypatch):
    root = old_data(tmp_path / "Data")
    wal = Path(str(root / paths.OLD_DB_FILE) + "-wal")
    wal.write_bytes(b"side")
    real = os.replace

    def replace(a, b):
        if str(a).endswith("-wal"):
            raise PermissionError("in use")
        return real(a, b)
    monkeypatch.setattr(paths.os, "replace", replace)
    dp = DataPaths(root)
    done = adopt_names(dp)
    assert not any("sqlite3" in line for line in done) and dp.db == root / paths.OLD_DB_FILE
    assert dp.db.exists() and wal.exists() and not (root / paths.DB_FILE).exists()      # everything was put back
    assert DataPaths(root).db == dp.db                                                 # and every part of the app still finds it
    monkeypatch.undo()
    wal.unlink()
    still = Database(dp.db)
    assert [a["handle"] for a in still.accounts()] == ["nova"]
    still.close()
    dp2 = DataPaths(root)
    assert any("sqlite3" in line for line in adopt_names(dp2)) and dp2.db.name == paths.DB_FILE   # the next start tries again


def test_backups_under_the_old_name_are_still_used_and_thinned(tmp_path):
    backups = tmp_path / "Backups"
    old = Database(tmp_path / paths.OLD_DB_FILE)
    old.add_account("nova")
    for day in ("2026-11-01", "2026-11-02", "2026-11-03"):
        old.copy_to(backups / f"tiktokwatch-{day}.sqlite3")
    old.close()
    dp = DataPaths(tmp_path)
    adopt_names(dp)
    assert [f.name[-17:-8] for f in paths.daily_copies(backups)] == ["026-11-01", "026-11-02", "026-11-03"]
    # a damaged database is put right from the newest copy, although that copy carries the old name
    dp.db.write_bytes(b"this is not a database" * 100)
    db, what = open_database(dp.db, backups, None)
    assert "2026-11-03" in what and [a["handle"] for a in db.accounts()] == ["nova"]
    assert list(tmp_path.glob("tthostkit.damaged-*.sqlite3"))
    # new copies carry the new name, and the oldest of both names go first
    import time
    made = db.daily_backup(backups, keep=3, now=time.mktime((2026, 11, 4, 12, 0, 0, 0, 0, -1)))
    assert made.name == "tthostkit-2026-11-04.sqlite3"
    assert sorted(f.name for f in backups.iterdir()) == ["tiktokwatch-2026-11-02.sqlite3", "tiktokwatch-2026-11-03.sqlite3", "tthostkit-2026-11-04.sqlite3"]
    # and erasing a person looks into the copies of both names
    names = {f.name for f in erase._copies(dp)}
    assert {"tiktokwatch-2026-11-03.sqlite3", "tthostkit-2026-11-04.sqlite3"} <= names and any(n.startswith("tthostkit.damaged-") for n in names)


def test_a_move_file_made_by_2_1_is_still_imported(tmp_path, monkeypatch):
    monkeypatch.setenv("TTHOSTKIT_SETTINGS_DIR", str(tmp_path / "s1"))
    s = Settings()
    dp = DataPaths(tmp_path / "pc1").ensure()
    db = Database(dp.db)
    db.add_account("nova")
    out = tmp_path / "move.zip"
    man = transfer.export_bundle(dp, s, out, {}, None, None, db=db)
    db.close()
    assert transfer.DB_NAME == "database/tthostkit.sqlite3" and transfer.DB_NAME in {r["name"] for r in man["files"]}
    old_style = tmp_path / "from-2.1.zip"                                    # the same file with the name 2.1 gave the database
    with zipfile.ZipFile(out) as zin, zipfile.ZipFile(old_style, "w", zipfile.ZIP_STORED) as zout:
        for info in zin.infolist():
            data = zin.read(info.filename)
            if info.filename == transfer.MANIFEST:
                m = json.loads(data)
                for row in m["files"]:
                    if row["name"] == transfer.DB_NAME:
                        row["name"] = transfer.OLD_DB_NAME
                data = json.dumps(m).encode("utf-8")
            zout.writestr(transfer.OLD_DB_NAME if info.filename == transfer.DB_NAME else info.filename, data)
    monkeypatch.setenv("TTHOSTKIT_SETTINGS_DIR", str(tmp_path / "s2"))
    s2 = Settings()
    dp2 = DataPaths(tmp_path / "pc2").ensure()
    assert transfer.import_bundle(old_style, dp2, s2, None, None, apply_now=True)["applied"]
    assert dp2.db.name == "tthostkit.sqlite3" and [a["handle"] for a in Database(dp2.db).accounts()] == ["nova"]
    with zipfile.ZipFile(out) as zf:
        assert not any("tiktokwatch" in n.lower() for n in zf.namelist())


def big_and_small(tmp_path):
    """A real database of some size, closed cleanly, and the side files a new empty one leaves when its app is killed."""
    import shutil
    import sqlite3
    real = tmp_path / "Data" / paths.DB_FILE
    real.parent.mkdir()
    db = Database(real)
    db.add_account("nova")
    c = db.conn()
    c.execute("CREATE TABLE filler(x)")
    c.executemany("INSERT INTO filler VALUES(?)", [("y" * 2000,) for _ in range(600)])
    c.commit()
    db.close()
    other = tmp_path / "other" / paths.DB_FILE
    other.parent.mkdir()
    c2 = sqlite3.connect(other)
    c2.execute("PRAGMA journal_mode=WAL")
    c2.execute("PRAGMA wal_autocheckpoint=0")
    c2.execute("CREATE TABLE t(a)")
    c2.execute("INSERT INTO t VALUES(1)")
    c2.commit()
    for ext in ("-wal", "-shm"):                                   # copied while it is open: as a killed app leaves them
        shutil.copy2(str(other) + ext, str(real) + ext)
    c2.close()
    return real


def test_side_files_of_another_database_are_set_aside_not_applied(tmp_path):
    real = big_and_small(tmp_path)
    size = real.stat().st_size
    assert size > 1_000_000 and paths.foreign_wal(real)
    db, what = open_database(real, real.parent / "Backups", None)
    assert what == "" and [a["handle"] for a in db.accounts()] == ["nova"]
    assert db.conn().execute("SELECT count(*) FROM filler").fetchone()[0] == 600
    db.close()
    assert real.stat().st_size >= size
    kept = list((real.parent / "Backups").glob("side-files-of-another-database-*/*"))
    assert sorted(f.name for f in kept) == [paths.DB_FILE + "-shm", paths.DB_FILE + "-wal"]      # moved, never deleted


def test_the_databases_own_side_files_are_left_alone(tmp_path):
    import shutil
    import sqlite3
    real = tmp_path / paths.DB_FILE
    db = Database(real)
    db.add_account("nova")
    db.close()
    c = sqlite3.connect(real)
    c.execute("PRAGMA wal_autocheckpoint=0")
    c.execute("INSERT INTO accounts(handle) VALUES('orion')")
    c.commit()                                                     # this write is only in the -wal file so far
    crash = tmp_path / "crash"
    crash.mkdir()
    for ext in ("", "-wal", "-shm"):
        shutil.copy2(str(real) + ext, str(crash / paths.DB_FILE) + ext)
    c.close()
    left = crash / paths.DB_FILE
    assert Path(str(left) + "-wal").stat().st_size > 0 and not paths.foreign_wal(left)
    assert paths.set_aside_foreign_wal(left, crash / "Backups") is None and not (crash / "Backups").exists()
    db2, _ = open_database(left, crash / "Backups", None)
    assert sorted(a["handle"] for a in db2.accounts()) == ["nova", "orion"]                       # nothing saved last is lost
    assert not paths.foreign_wal(tmp_path / "missing.sqlite3")
