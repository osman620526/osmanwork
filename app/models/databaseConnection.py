import sqlite3

class DatabaseConnection:
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = None
        

    def __enter__(self):
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)     
        return self.conn.cursor()
    
    def __exit__(self, exc_type, exc, tb):
        # Commit only if no exception occurred
        if self.conn is not None:
            if exc_type is None:
                self.conn.commit()
            self.conn.close()

#with DatabaseConnection("data/questions.db") as cursor:
#   cursor.execute("SELECT * FROM questions LIMIT 10")
 #   rows = cursor.fetchall()
  #  for row in rows:
  #      print(row)