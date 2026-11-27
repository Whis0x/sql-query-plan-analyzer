import pathlib
import sqlite3
import unittest


class TestSqlQueryPlan(unittest.TestCase):
    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        schema = pathlib.Path("schema.sql").read_text()
        self.conn.executescript(schema)

    def tearDown(self):
        self.conn.close()

    def test_indexed_join_uses_index_scan(self):
        plan = self.conn.execute(
            "EXPLAIN QUERY PLAN SELECT * FROM orders WHERE user_id = 42"
        ).fetchall()
        details = " ".join(row[3] for row in plan)
        self.assertIn("idx_orders_user_id", details)

    def test_unique_email_constraint_enforced(self):
        self.conn.execute("INSERT INTO users (email, region) VALUES ('a@b.com', 'NG')")
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("INSERT INTO users (email, region) VALUES ('a@b.com', 'US')")


if __name__ == "__main__":
    unittest.main()
