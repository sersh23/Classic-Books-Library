# load_books.py
from project import db, app, BookModel, insert_books_to_db
from helpers import build_master_catalog

with app.app_context():
    db.create_all()
    if BookModel.query.count() == 0:
        all_books = build_master_catalog(do_enrich=False)
        for book in all_books[:5]:
            print(book)
        try:
            insert_books_to_db(all_books)
            print(f"Database initialized with {len(all_books)} books.")
        except Exception as e:
            print(f"Error inserting books: {e}")
            db.session.rollback()
