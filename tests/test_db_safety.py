"""The database's safety net: upgrades, backups, a damaged file, and writes that fail."""
from __future__ import annotations

import sqlite3
import threading
import time
from pathlib import Path

import pytest

from tthostkit import db as dbm
from tthostkit.app import open_database
from tthostkit.db import Database


def version_1(path: Path) -> None:
    """A database as version 1 of the schema made it: the same tables, without what later versions added."""
    c = sqlite3.connect(path)
    ddl = dbm.DDL
    columns = []                                     # (table, column) a later version added with ALTER TABLE
    for steps in dbm.MIGRATIONS.values():            # every index a later version added is missing from a version-1 file
        for sql in steps:
            if sql.startswith("ALTER TABLE"):
                words = sql.split()
                columns.append((words[2], words[5]))
                continue
            assert sql + ";" in ddl, sql             # and a new database is born with each of them
            ddl = ddl.replace(sql + ";", "")
    c.executescript(ddl)
    for table, col in columns:                       # a new database is born with each added column too
        assert col in [r[1] for r in c.execute(f"PRAGMA table_info({table})")], (table, col)
        c.execute(f"ALTER TABLE {table} DROP COLUMN {col}")
    c.execute("INSERT INTO meta VALUES('schema_version', '1')")
    c.execute("INSERT INTO accounts(handle, nickname) VALUES('nova', 'Nova')")
    c.execute("INSERT INTO sightings(session_id, host_handle, ts, user_id) VALUES(1, 'nova', 5, 'u1')")
    c.commit()
    c.close()


def indexes(db: Database) -> set[str]:
    return {r[0] for r in db.q("SELECT name FROM sqlite_master WHERE type='index'")}


def test_a_new_database_is_born_at_the_current_version(tmp_path):
    db = Database(tmp_path / "a.sqlite3")
    assert db.schema_version() == dbm.SCHEMA_VERSION and "ix_sightings_ts" in indexes(db)
    assert not list(tmp_path.glob("*.before-*"))                        # nothing to copy when nothing is upgraded


def test_an_older_database_is_copied_then_upgraded_and_keeps_its_rows(tmp_path):
    p = tmp_path / "a.sqlite3"
    version_1(p)
    c = sqlite3.connect(p)
    before = {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='index'")}
    c.close()
    added = {"ix_sightings_ts", "ix_users_find", "ix_relations_seen", "ix_events_acc_kind", "ix_sightings_host", "ix_guests_host",
             "ix_posts_id"}
    assert not before & added                                           # the version-1 file really is without them
    db = Database(p)
    assert db.schema_version() == dbm.SCHEMA_VERSION == 4 and added <= indexes(db)
    assert [a["handle"] for a in db.accounts()] == ["nova"]
    copy = tmp_path / f"a.before-v{dbm.SCHEMA_VERSION}.sqlite3"
    assert copy.exists()
    old = sqlite3.connect(copy)
    assert old.execute("SELECT value FROM meta WHERE key='schema_version'").fetchone()[0] == "1"
    assert old.execute("SELECT handle FROM accounts").fetchone()[0] == "nova"
    old.close()
    Database(p)                                                         # opening again upgrades nothing and copies nothing new
    assert len(list(tmp_path.glob("*.before-*"))) == 1


def test_every_version_has_its_steps_and_they_only_add():
    assert set(dbm.MIGRATIONS) == set(range(1, dbm.SCHEMA_VERSION))
    for steps in dbm.MIGRATIONS.values():
        for sql in steps:
            head = sql.strip().upper()
            assert head.startswith(("CREATE TABLE IF NOT EXISTS", "CREATE INDEX IF NOT EXISTS", "ALTER TABLE")), sql
            assert " DROP " not in f" {head} " and "RENAME" not in head, sql
            if head.startswith("ALTER TABLE"):
                assert " ADD COLUMN " in head and "NOT NULL" not in head or " DEFAULT " in head, sql


def test_an_upgrade_that_fails_changes_nothing_and_says_where_the_copy_is(tmp_path, monkeypatch):
    p = tmp_path / "a.sqlite3"
    version_1(p)
    monkeypatch.setitem(dbm.MIGRATIONS, 1, ["CREATE INDEX IF NOT EXISTS ix_ok ON sightings(ts)", "ALTER TABLE nothing_here ADD COLUMN x"])
    with pytest.raises(dbm.UpgradeFailed, match="Nothing was changed"):
        Database(p)
    c = sqlite3.connect(p)
    assert c.execute("SELECT value FROM meta WHERE key='schema_version'").fetchone()[0] == "1"
    assert c.execute("SELECT 1 FROM sqlite_master WHERE name='ix_ok'").fetchone() is None     # the first step was undone too
    assert c.execute("SELECT handle FROM accounts").fetchone()[0] == "nova"
    c.close()


def test_a_database_from_a_newer_version_is_used_as_it_is(tmp_path):
    p = tmp_path / "a.sqlite3"
    Database(p).x("UPDATE meta SET value='99' WHERE key='schema_version'")
    db = Database(p)                                                    # an update that was undone must still start
    assert db.schema_version() == 99 and db.add_account("orion")


def test_one_backup_a_day_and_only_the_newest_are_kept(tmp_path):
    db = Database(tmp_path / "tthostkit.sqlite3")
    db.add_account("nova")
    day = 86400
    start = time.mktime((2026, 11, 1, 12, 0, 0, 0, 0, -1))
    made = [db.daily_backup(tmp_path / "Backups", keep=3, now=start + i * day) for i in range(5)]
    assert all(made) and db.daily_backup(tmp_path / "Backups", keep=3, now=start + 4 * day + 60) is None   # one a day
    left = sorted(f.name for f in (tmp_path / "Backups").iterdir())
    assert left == ["tthostkit-2026-11-03.sqlite3", "tthostkit-2026-11-04.sqlite3", "tthostkit-2026-11-05.sqlite3"]
    copy = Database(tmp_path / "Backups" / left[-1])
    assert [a["handle"] for a in copy.accounts()] == ["nova"] and copy.check() == "ok"


def test_a_damaged_database_is_moved_aside_and_the_newest_backup_restored(tmp_path):
    p, backups = tmp_path / "tthostkit.sqlite3", tmp_path / "Backups"
    db = Database(p)
    db.add_account("nova")
    db.daily_backup(backups)
    db.add_account("orion")                                             # after the backup: this one will be lost, and the message says so
    db.close()
    p.write_bytes(b"this is not a database" * 100)
    told = []
    db2, what = open_database(p, backups, lambda title, text: told.append((title, text)))
    assert [a["handle"] for a in db2.accounts()] == ["nova"]
    assert "backup" in what and told and "Recordings and chat files are not affected" in told[0][1]
    kept = list(tmp_path.glob("tthostkit.damaged-*.sqlite3"))
    assert len(kept) == 1 and kept[0].read_bytes().startswith(b"this is not")      # never deleted


def test_a_damaged_database_with_no_backup_starts_empty_and_keeps_the_file(tmp_path):
    p = tmp_path / "tthostkit.sqlite3"
    p.write_bytes(b"garbage" * 500)
    told = []
    db, what = open_database(p, tmp_path / "Backups", lambda title, text: told.append(title))
    assert db.accounts() == [] and "no backup" in what and told
    assert list(tmp_path.glob("tthostkit.damaged-*.sqlite3"))


def test_a_healthy_database_opens_without_a_word(tmp_path):
    p = tmp_path / "tthostkit.sqlite3"
    Database(p).add_account("nova")
    told = []
    db, what = open_database(p, tmp_path / "Backups", lambda *a: told.append(a))
    assert what == "" and not told and [a["handle"] for a in db.accounts()] == ["nova"]


def test_a_write_that_fails_does_not_leave_the_database_locked(tmp_path):
    db = Database(tmp_path / "a.sqlite3")
    aid = db.add_account("nova")
    with pytest.raises(sqlite3.Error):
        with db._wlock:                                                 # a write made of several statements, the second one wrong
            db.conn().execute("UPDATE accounts SET nickname='half' WHERE id=?", (aid,))
            db.conn().execute("INSERT INTO no_such_table VALUES(1)")
    assert not db.conn().in_transaction
    done = []

    def other():
        Database(tmp_path / "a.sqlite3").x("UPDATE accounts SET nickname='from another thread' WHERE id=?", (aid,))
        done.append(1)
    t = threading.Thread(target=other)
    t.start()
    t.join(8)
    assert done, "another writer was left waiting on the failed one"
    assert db.one("SELECT nickname FROM accounts WHERE id=?", (aid,))["nickname"] == "from another thread"
