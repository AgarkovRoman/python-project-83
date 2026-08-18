from datetime import UTC, datetime

from page_analyzer.db import get_connection


class UrlRepository:
    def get_all(self):
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute('SELECT id, name, created_at FROM urls ORDER BY id DESC')
            return cur.fetchall()

    def find_by_id(self, id):
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute('SELECT id, name, created_at FROM urls WHERE id = %s', (id,))
            return cur.fetchone()

    def find_by_name(self, name):
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute('SELECT id, name, created_at FROM urls WHERE name = %s', (name,))
            return cur.fetchone()

    def save(self, name):
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(
                'INSERT INTO urls (name, created_at) VALUES (%s, %s) RETURNING id',
                (name, datetime.now(UTC).date()),
            )
            new_id = cur.fetchone()['id']
        conn.commit()
        return new_id
