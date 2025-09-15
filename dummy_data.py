import sqlite3

def dummy_data():
    conn = sqlite3.connect("library.db")
    cursor = conn.cursor()

    authors = [
    ("George Orwell", "orwell@example.com"),
    ("Jane Austen", "austen@example.com"),
    ("Mark Twain", "twain@example.com"),
    ("J.K. Rowling", "rowling@example.com"),
    ("J.R.R. Tolkien", "tolkien@example.com"),
    ("Ernest Hemingway", "hemingway@example.com"),
    ("F. Scott Fitzgerald", "fitzgerald@example.com"),
    ("Leo Tolstoy", "tolstoy@example.com"),
    ("Charles Dickens", "dickens@example.com"),
    ("Harper Lee", "lee@example.com"),
    ("Mary Shelley", "shelley@example.com"),
    ("H.G. Wells", "wells@example.com"),
    ("Arthur Conan Doyle", "doyle@example.com"),
    ("Agatha Christie", "christie@example.com"),
    ("C.S. Lewis", "lewis@example.com"),
    ("Gabriel Garcia Marquez", "marquez@example.com"),
    ("Homer", "homer@example.com"),
    ("Victor Hugo", "hugo@example.com"),
    ("Fyodor Dostoevsky", "dostoevsky@example.com"),
    ("William Shakespeare", "shakespeare@example.com"),
]
    cursor.executemany("INSERT INTO authors(name, email) VALUES (?,?)", authors)

    cursor.execute("SELECT id, name FROM authors;")
    authors_map = {name: id for id, name in cursor.fetchall()}

    books = [
    ("1984", "9780451524935", 1949, authors_map["George Orwell"]),
    ("Animal Farm", "9780451526342", 1945, authors_map["George Orwell"]),
    ("Pride and Prejudice", "9780141439518", 1813, authors_map["Jane Austen"]),
    ("Adventures of Huckleberry Finn", "9780486280615", 1884, authors_map["Mark Twain"]),
    ("Harry Potter and the Philosopher's Stone", "9780747532699", 1997, authors_map["J.K. Rowling"]),
    ("Harry Potter and the Chamber of Secrets", "9780747538493", 1998, authors_map["J.K. Rowling"]),
    ("The Hobbit", "9780547928227", 1937, authors_map["J.R.R. Tolkien"]),
    ("The Lord of the Rings", "9780544003415", 1954, authors_map["J.R.R. Tolkien"]),
    ("The Old Man and the Sea", "9780684801223", 1952, authors_map["Ernest Hemingway"]),
    ("The Sun Also Rises", "9780743297332", 1926, authors_map["Ernest Hemingway"]),
    ("The Great Gatsby", "9780743273565", 1925, authors_map["F. Scott Fitzgerald"]),
    ("War and Peace", "9780199232765", 1869, authors_map["Leo Tolstoy"]),
    ("Anna Karenina", "9780143035008", 1877, authors_map["Leo Tolstoy"]),
    ("A Tale of Two Cities", "9780486417769", 1859, authors_map["Charles Dickens"]),
    ("To Kill a Mockingbird", "9780061120084", 1960, authors_map["Harper Lee"]),
    ("Frankenstein", "9780486282114", 1818, authors_map["Mary Shelley"]),
    ("The Time Machine", "9780553213515", 1895, authors_map["H.G. Wells"]),
    ("Sherlock Holmes: A Study in Scarlet", "9780486474915", 1887, authors_map["Arthur Conan Doyle"]),
    ("Murder on the Orient Express", "9780062693662", 1934, authors_map["Agatha Christie"]),
    ("The Chronicles of Narnia: The Lion, the Witch and the Wardrobe", "9780064471046", 1950, authors_map["C.S. Lewis"]),
    ("One Hundred Years of Solitude", "9780060883287", 1967, authors_map["Gabriel Garcia Marquez"]),
    ("The Iliad", "9780140275360", -750, authors_map["Homer"]),
    ("Les Misérables", "9780451419439", 1862, authors_map["Victor Hugo"]),
    ("Crime and Punishment", "9780486415871", 1866, authors_map["Fyodor Dostoevsky"]),
    ("Hamlet", "9780743477123", 1603, authors_map["William Shakespeare"]),
]

    cursor.executemany("INSERT INTO books (title, isbn, published_year, author_id) VALUES (?, ?, ?, ?);", books)

    conn.commit()
    conn.close()
    print("Dummy data added")

if __name__ == "__main__":
    dummy_data()