import sqlite3

import pytest

import main as main_module


def _sql(db_path, query, params=()):
    conn = sqlite3.connect(str(db_path))
    rows = conn.execute(query, params).fetchall()
    conn.commit()
    conn.close()
    return rows


@pytest.fixture
def wish(client, db_path):
    """Wishlist (id 10) holding card 1, tagged with deck 1's name."""
    _sql(db_path, "INSERT INTO decks (id, name, is_wishlist) VALUES (10, 'wishlist', 1)")
    _sql(db_path, "INSERT INTO deck_cards (deck_id, card_id) VALUES (10, 1)")
    _sql(db_path, "INSERT INTO deck_card_tags (deck_id, card_id, tag) VALUES (10, 1, 'test deck')")
    return client


def _tags(db_path, deck_id=10):
    return sorted(r[0] for r in _sql(
        db_path, "SELECT tag FROM deck_card_tags WHERE deck_id = ?", (deck_id,)))


def _v7_db(tmp_path, monkeypatch, names):
    db = tmp_path / "v7.db"
    monkeypatch.setattr(main_module, "DB_PATH", db)
    conn = sqlite3.connect(str(db))
    conn.executescript("""
        CREATE TABLE schema_version (version INTEGER NOT NULL, cards_last_refreshed TEXT);
        INSERT INTO schema_version VALUES (7, NULL);
        CREATE TABLE decks (id INTEGER PRIMARY KEY, name TEXT NOT NULL,
                            built INTEGER NOT NULL DEFAULT 0);
        CREATE TABLE deck_cards (deck_id INTEGER, card_id INTEGER,
                                 is_commander INTEGER DEFAULT 0, is_considering INTEGER DEFAULT 0);
    """)
    for name in names:
        conn.execute("INSERT INTO decks (name, built) VALUES (?, 1)", (name,))
    conn.commit()
    conn.close()
    return db


def test_migration_flags_existing_wishlist(tmp_path, monkeypatch):
    db = _v7_db(tmp_path, monkeypatch, ["Lazav", "Wishlist"])
    main_module.migrate_database()
    main_module.migrate_database()
    assert _sql(db, "SELECT name, built, is_wishlist FROM decks ORDER BY id") == [
        ("Lazav", 1, 0), ("Wishlist", 0, 1)]


def test_migration_creates_wishlist_when_missing(tmp_path, monkeypatch):
    db = _v7_db(tmp_path, monkeypatch, ["Lazav"])
    main_module.migrate_database()
    main_module.migrate_database()
    assert _sql(db, "SELECT name FROM decks WHERE is_wishlist = 1") == [("wishlist",)]


def test_deck_list_carries_wishlist_flag(wish):
    flags = {d["id"]: d["is_wishlist"] for d in wish.get("/api/decks").json()}
    assert flags == {1: False, 10: True}


@pytest.mark.parametrize("method,url,body", [
    ("patch", "/api/decks/10", {"name": "other"}),
    ("patch", "/api/decks/10", {"built": True}),
    ("delete", "/api/decks/10", None),
    ("patch", "/api/decks/10/cards/1", {"is_commander": True}),
    ("patch", "/api/decks/10/cards/1", {"is_considering": True}),
])
def test_wishlist_rejects_deck_only_actions(wish, method, url, body):
    r = wish.request(method.upper(), url, json=body)
    assert r.status_code == 400


def test_wishlist_quantity_can_change(wish):
    r = wish.patch("/api/decks/10/cards/1", json={"quantity": 3})
    assert r.status_code == 200 and r.json()["quantity"] == 3


def test_rename_retags_wishlist_cards_only(wish, db_path):
    _sql(db_path, "INSERT INTO deck_card_tags (deck_id, card_id, tag) VALUES (1, 1, 'test deck')")
    wish.patch("/api/decks/1", json={"name": "Karador, Ghost"})
    assert _tags(db_path) == ["karador ghost"]
    assert _tags(db_path, 1) == ["test deck"]


def test_rename_merges_with_existing_new_tag(wish, db_path):
    _sql(db_path, "INSERT INTO deck_card_tags (deck_id, card_id, tag) VALUES (10, 1, 'rats')")
    assert wish.patch("/api/decks/1", json={"name": "Rats"}).status_code == 200
    assert _tags(db_path) == ["rats"]


def test_rename_keeps_tag_when_another_deck_shares_it(wish, db_path):
    _sql(db_path, "INSERT INTO decks (id, name) VALUES (2, 'TEST DECK')")
    wish.patch("/api/decks/1", json={"name": "Rats"})
    assert _tags(db_path) == ["test deck"]


def test_rename_case_only_keeps_tag(wish, db_path):
    wish.patch("/api/decks/1", json={"name": "TEST, Deck"})
    assert _tags(db_path) == ["test deck"]


def test_delete_deck_keeps_wishlist_tag(wish, db_path):
    assert wish.delete("/api/decks/1").status_code == 204
    assert _tags(db_path) == ["test deck"]
