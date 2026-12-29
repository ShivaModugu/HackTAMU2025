import re
import threading

import mysql.connector
from mysql.connector import Error

CALL_PATTERN = re.compile(r"^\s*CALL\s+`?([A-Za-z0-9_]+)`?\s*\(", re.IGNORECASE)


class Database:
    def __init__(self, db_config):
        self.db_config = db_config
        self.connection = None
        self._lock = threading.RLock()

    def connect(self):
        """Establish a connection to the MySQL database."""
        with self._lock:
            if self.connection is None or not self.connection.is_connected():
                try:
                    self.connection = mysql.connector.connect(
                        host=self.db_config['host'],
                        user=self.db_config['user'],
                        password=self.db_config['password'],
                        database=self.db_config['dbname'],
                        port=self.db_config.get('port', 3306)  # Default MySQL port
                    )
                    if self.connection.is_connected():
                        print("Connected to the database successfully")
                except Error as e:
                    print(f"Database Connection Failed: {e}")
                    raise

    def execute_query(
        self,
        query,
        params=None,
        fetchone=False,
        fetchall=False,
        return_lastrowid=False,
    ):
        """Execute a query on the database."""
        with self._lock:
            self.connect()  # Ensure the connection is open before executing the query
            cursor = None
            result_cursors = []
            try:
                cursor = self.connection.cursor(dictionary=True)  # Return results as dict
                procedure_call = CALL_PATTERN.match(query)
                if procedure_call:
                    cursor.callproc(procedure_call.group(1), params or ())
                    result_cursors = list(cursor.stored_results())
                    result_cursor = result_cursors[0] if result_cursors else None
                    if fetchone:
                        result = result_cursor.fetchone() if result_cursor else None
                        self.connection.commit()
                        return result
                    elif fetchall:
                        result = result_cursor.fetchall() if result_cursor else []
                        self.connection.commit()
                        return result
                    else:
                        self.connection.commit()
                        return None

                cursor.execute(query, params)
                if fetchone:
                    result = cursor.fetchone()
                    self.connection.commit()
                    return result
                elif fetchall:
                    result = cursor.fetchall()
                    self.connection.commit()
                    return result
                else:
                    self.connection.commit()
                    return cursor.lastrowid if return_lastrowid else None
            except Error as e:
                print(f"Error executing query: {e}")
                self.connection.rollback()
                raise
            finally:
                for result_cursor in result_cursors:
                    result_cursor.close()
                if cursor is not None:
                    cursor.close()

    def close(self):
        """Close the database connection."""
        with self._lock:
            if self.connection is not None:
                self.connection.close()
                self.connection = None
                print("Database connection closed")
