import json
import re
import sqlite3
from urllib.parse import urlparse, parse_qs
from http.server import BaseHTTPRequestHandler, HTTPServer

DB_NAME = "library.db"

def get_db():
    return sqlite3.connect(DB_NAME)

#validation
def validate_author(data):
    if "name" not in data or len(data["name"].strip()) < 2:
        return "Name is required and must be at least 2 characters long"
    if "email" not in data:
        return "Email is required"
    email_pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    if not re.match(email_pattern, data["email"]):
        return "Email must be a valid format"
    return None

def validate_book(data):
    if "title" not in data or len(data["title"].strip()) < 1:
        return "Title is required and must be at least 1 character long"
    if "published_year" not in data or not isinstance(data["published_year"], int):
        return "Published Year must be an integer"
    if data["published_year"] < 0 or data["published_year"] > 2100:
        return "Published Year must be between 0 and 2100"
    if "isbn" not in data:
        return "ISBN is required"
    if not re.match(r"^\d{10}$", str(data["isbn"])):
        return "ISBN must be exactly 10 digits"
    if "author_id" not in data:
        return "Author ID is required"
    return None

#handler
class MyHandler(BaseHTTPRequestHandler):
    def _set_headers(self, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()

    def _send_error(self, status, message):
        self._set_headers(status)
        self.wfile.write(json.dumps({"error": message}).encode())

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)

        conn = get_db()
        cur = conn.cursor()

        #/authors
        if path == "/authors":
            query = "SELECT a.id, a.name, a.email, a.created_at, COUNT(b.id) as book_count FROM authors a LEFT JOIN books b ON a.id=b.author_id"
            filters = []
            args = []

            # Filter by name
            if "name" in params:
                filters.append("a.name LIKE ?")
                args.append(f"%{params['name'][0]}%")

            if filters:
                query += " WHERE " + " AND ".join(filters)

            query += " GROUP BY a.id"

            #sorting
            sort = params.get("sort", ["book_count"])[0]
            order = params.get("order", ["desc"])[0].upper()
            if sort not in ["book_count", "name", "created_at"]:
                sort = "book_count"
            if order not in ["ASC", "DESC"]:
                order = "DESC"
            query += f" ORDER BY {sort} {order}"

            cur.execute(query, args)
            authors = [
                {"id": row[0], "name": row[1], "email": row[2], "created_at": row[3], "book_count": row[4]}
                for row in cur.fetchall()
            ]
            self._set_headers()
            self.wfile.write(json.dumps(authors).encode())

        elif path.startswith("/authors/"):
            author_id = path.split("/")[-1]
            cur.execute("SELECT id, name, email, created_at FROM authors WHERE id=?", (author_id,))
            row = cur.fetchone()
            if not row:
                self._send_error(404, "Author not found")
            else:
                cur.execute("SELECT id, title, isbn, published_year, created_at FROM books WHERE author_id=?", (author_id,))
                books = [
                    {"id": b[0], "title": b[1], "isbn": b[2], "published_year": b[3], "created_at": b[4]}
                    for b in cur.fetchall()
                ]
                author = {"id": row[0], "name": row[1], "email": row[2], "created_at": row[3], "books": books}
                self._set_headers()
                self.wfile.write(json.dumps(author).encode())

        #/books
        elif path == "/books":
            query = """
                SELECT b.id, b.title, b.isbn, b.published_year, a.name, b.created_at
                FROM books b JOIN authors a ON b.author_id = a.id
            """
            filters = []
            args = []

            if "title" in params:
                filters.append("b.title LIKE ?")
                args.append(f"%{params['title'][0]}%")
            if "author" in params:
                filters.append("a.name LIKE ?")
                args.append(f"%{params['author'][0]}%")
            if "year" in params:
                filters.append("b.published_year=?")
                args.append(params["year"][0])

            if filters:
                query += " WHERE " + " AND ".join(filters)

            #sorting
            sort = params.get("sort", ["created_at"])[0]
            order = params.get("order", ["asc"])[0].upper()
            if sort not in ["title", "published_year", "created_at"]:
                sort = "created_at"
            if order not in ["ASC", "DESC"]:
                order = "ASC"
            query += f" ORDER BY b.{sort} {order}"

            cur.execute(query, args)
            books = [
                {"id": r[0], "title": r[1], "isbn": r[2], "published_year": r[3], "author": r[4], "created_at": r[5]}
                for r in cur.fetchall()
            ]
            self._set_headers()
            self.wfile.write(json.dumps(books).encode())

        elif path.startswith("/books/"):
            book_id = path.split("/")[-1]
            cur.execute("""
                SELECT b.id, b.title, b.isbn, b.published_year, b.created_at,
                       a.id, a.name, a.email, a.created_at
                FROM books b JOIN authors a ON b.author_id = a.id
                WHERE b.id=?
            """, (book_id,))
            row = cur.fetchone()
            if not row:
                self._send_error(404, "Book not found")
            else:
                book = {
                    "id": row[0],
                    "title": row[1],
                    "isbn": row[2],
                    "published_year": row[3],
                    "created_at": row[4],
                    "author": {
                        "id": row[5],
                        "name": row[6],
                        "email": row[7],
                        "created_at": row[8]
                    }
                }
                self._set_headers()
                self.wfile.write(json.dumps(book).encode())

        else:
            self._send_error(404, "Not found")

        conn.close()

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        data = json.loads(body.decode()) if body else {}

        conn = get_db()
        cur = conn.cursor()

        #POST /authors
        if path == "/authors":
            error = validate_author(data)
            if error:
                self._set_headers(400)
                self.wfile.write(json.dumps({"error": error}).encode())
                return
            try:
                cur.execute("INSERT INTO authors (name, email) VALUES (?, ?)", 
                            (data["name"], data["email"]))
                conn.commit()
                self._set_headers(201)
                self.wfile.write(json.dumps({"message": "Author created"}).encode())
            except Exception as e:
                self._set_headers(400)
                self.wfile.write(json.dumps({"error": str(e)}).encode())

        #POST /books
        elif path == "/books":
            error = validate_book(data)
            if error:
                self._set_headers(400)
                self.wfile.write(json.dumps({"error": error}).encode())
                return
            try:
                cur.execute("""
                    INSERT INTO books (title, isbn, published_year, author_id)
                    VALUES (?, ?, ?, ?)
                """, (data["title"], data["isbn"], data["published_year"], data["author_id"]))
                conn.commit()
                self._set_headers(201)
                self.wfile.write(json.dumps({"message": "Book created"}).encode())
            except Exception as e:
                self._set_headers(400)
                self.wfile.write(json.dumps({"error": str(e)}).encode())

        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "Not found"}).encode())

        conn.close()

    def do_PUT(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path.startswith("/books/"):
            book_id = path.split("/")[-1]

            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            data = json.loads(body.decode()) if body else {}

            error = validate_book(data)
            if error:
                self._set_headers(400)
                self.wfile.write(json.dumps({"error": error}).encode())
                return

            conn = get_db()
            cur = conn.cursor()
            try:
                cur.execute("""
                    UPDATE books SET title=?, isbn=?, published_year=?, author_id=?
                    WHERE id=?
                """, (data["title"], data["isbn"], data["published_year"], data["author_id"], book_id))
                conn.commit()
                if cur.rowcount == 0:
                    self._set_headers(404)
                    self.wfile.write(json.dumps({"error": "Book not found"}).encode())
                else:
                    self._set_headers(200)
                    self.wfile.write(json.dumps({"message": "Book updated"}).encode())
            except Exception as e:
                self._set_headers(400)
                self.wfile.write(json.dumps({"error": str(e)}).encode())
            conn.close()
        else:
            self._set_headers(404)
            self.wfile.write(json.dumps({"error": "Not found"}).encode())

#server
def run(server_class=HTTPServer, handler_class=MyHandler, port=8000):
    server = server_class(("localhost", port), handler_class)
    print(f"🚀 Server running on http://localhost:{port}")
    server.serve_forever()

if __name__ == "__main__":
    run()
