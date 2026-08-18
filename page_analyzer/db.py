import os

import psycopg
from flask import g
from psycopg.rows import dict_row


def get_connection():
    if 'db_conn' not in g:
        g.db_conn = psycopg.connect(
            os.getenv('DATABASE_URL'), row_factory=dict_row
        )
    return g.db_conn


def close_connection(exception=None):
    conn = g.pop('db_conn', None)
    if conn is not None:
        conn.close()
