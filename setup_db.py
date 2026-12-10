#!/usr/bin/env python3
"""Build yelp.db (SQLite) from schema.sql and sample_data.sql.

    python setup_db.py            # creates yelp.db, refuses to overwrite it
    python setup_db.py --reset    # deletes yelp.db first
    python setup_db.py --path other.db
"""

import argparse
import os
import sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))


def build(path, reset=False):
    if os.path.exists(path):
        if not reset:
            raise SystemExit(f"{path} already exists. Use --reset to rebuild it.")
        os.remove(path)
    conn = sqlite3.connect(path)
    for name in ("schema.sql", "sample_data.sql"):
        with open(os.path.join(HERE, name), encoding="utf-8") as f:
            conn.executescript(f.read())
    conn.commit()
    counts = {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
              for t in ("Business", "User_yelp", "Review", "Friendship")}
    conn.close()
    return counts


def main():
    parser = argparse.ArgumentParser(description="Build the sample SQLite database.")
    parser.add_argument("--path", default=os.path.join(HERE, "yelp.db"))
    parser.add_argument("--reset", action="store_true", help="delete the database first")
    args = parser.parse_args()
    counts = build(args.path, args.reset)
    print(f"Built {args.path}: " + ", ".join(f"{n} {t}" for t, n in counts.items()))
    print("Log in with a sample user ID, e.g. usrAvaDemo000000000001")


if __name__ == "__main__":
    main()
