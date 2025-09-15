Python REST API for Library Management System(Without using Django)

This project is a simple REST API built without Django or any external web frameworks. It implements a CRUD API using only Python’s built-in modules and SQLite.  

The API supports managing authors and books, with validation, filtering, sorting, and relational lookups as mentioned.



- Authors CRUD
  - 'GET /authors'  List all authors (filter by name, sort by number of books).
  - 'POST /authors' -- Create a new author.
  - 'GET /authors/:id' -- Get details of a single author (includes their books).
  - 'PUT /authors/:id' -- Update an author.
  - 'DELETE /authors/:id' -- Delete an author.

- Books CRUD
  - 'GET /books' -- List all books (filter by title, author, year, sort by fields).
  - 'POST /books' -- Create a new book.
  - 'GET /books/:id' -- Get details of a single book (includes author).
  - 'PUT /books/:id' -- Update a book.
  - 'DELETE /books/:id' -- Delete a book.

- Validation
  - Authors:
    - Name: required, min 2 chars
    - Email: required, valid format
  - Books:
    - Title: required, min 1 char
    - Published Year: must be a valid year
    - ISBN: exactly 10 digits (no spaces, dashes, or letters)

- Filtering & Sorting
  - '/authors?name=orwell&sort=books&order=desc'
  - '/books?title=harry&author=rowling&year=1997&sort=published_year&order=asc'

- Error Handling
  - 400 -- Bad request (validation failure, invalid query).
  - 404 -- Resource not found.
  - 500 -- Server error.

---

## Project Setup

### 1. Clone the repository

'''bash
git clone https://github.com/yourusername/python-rest-api.git
cd python-rest-api
'''

### 2. Set up the database

Run the migration file to create tables:

'''bash
python migrate.py
'''

Seed the database with sample authors and books:

'''bash
python seed.py
'''

---

## Dependencies

This project uses only the **Python standard library**.  
No external dependencies are required.  

Tested with **Python 3.10+**.  

---

## Running the API

Start the server:

'''bash
python app.py
'''

The server will start at:

'''
http://localhost:8000
'''

You can now use 'curl', 'Postman', or a browser to test endpoints.  

Example request:

'''bash
curl http://localhost:8000/authors
'''