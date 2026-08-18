from datetime import UTC, datetime

import psycopg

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


class UrlCheckRepository:
    def find_by_url_id(self, url_id):
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(
                'SELECT id, url_id, status_code, h1, title, description, created_at '
                'FROM url_checks WHERE url_id = %s ORDER BY id DESC',
                (url_id,),
            )
            return cur.fetchall()

    def get_last_checks(self):
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(
                'SELECT DISTINCT ON (url_id) url_id, status_code, created_at '
                'FROM url_checks ORDER BY url_id, id DESC'
            )
            return {row['url_id']: row for row in cur.fetchall()}

    def save(self, url_id, check_data):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    'INSERT INTO url_checks '
                    '(url_id, status_code, h1, title, description, created_at) '
                    'VALUES (%s, %s, %s, %s, %s, %s) RETURNING id',
                    (
                        url_id,
                        check_data['status_code'],
                        check_data['h1'],
                        check_data['title'],
                        check_data['description'],
                        datetime.now(UTC).date(),
                    ),
                )
                new_id = cur.fetchone()['id']
            conn.commit()
            return new_id
        except psycopg.Error:
            conn.rollback()
            raise
