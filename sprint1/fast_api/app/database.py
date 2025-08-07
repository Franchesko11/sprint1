import os
from dotenv import load_dotenv
import psycopg2
from psycopg2 import sql

load_dotenv()


class Database:
    def __init__(self):
        self.conn = None
        self.cursor = None

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def connect(self):
        try:
            self.conn = psycopg2.connect(
                host=os.getenv('FSTR_DB_HOST'),
                port=os.getenv('FSTR_DB_PORT'),
                dbname=os.getenv('FSTR_DB_NAME'),
                user=os.getenv('FSTR_DB_LOGIN'),
                password=os.getenv('FSTR_DB_PASS')
            )
            self.cursor = self.conn.cursor()
        except Exception as e:
            print(f"Database connection error: {e}")
            raise

    def close(self):
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()

    def execute(self, query, params=None):
        try:
            self.cursor.execute(query, params)
            self.conn.commit()
            return self.cursor
        except Exception as e:
            self.conn.rollback()
            print(f"Database error: {e}")
            raise

    def fetch_one(self, query, params=None):
        self.execute(query, params)
        return self.cursor.fetchone()

    def fetch_all(self, query, params=None):
        self.execute(query, params)
        return self.cursor.fetchall()