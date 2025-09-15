import sqlite3

def dummy_data():
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()

    cursor.execute("SELECT id, name FROM authors;")
    authors_map = {name: id for id, name in cursor.fetchall()}

    conn.commit()
    conn.close()
    print(authors_map)

if __name__ == "__main__":
    dummy_data()