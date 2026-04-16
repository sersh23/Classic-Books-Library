from project import app, db, BookModel
from helpers import build_classic_lookup, enrich_single_book

with app.app_context():
    classic_lookup = build_classic_lookup()
    books_to_enrich = BookModel.query.filter(
        (BookModel.author == "unknown") |
        (BookModel.year == "unknown") |
        (BookModel.language == "unknown") |
        (BookModel.subjects == "unknown") |
        (BookModel.genre == "unknown") |
        (BookModel.cover_url == "unknown")|
        (BookModel.cover_url == None)
    ).all()

    print(f"Found {len(books_to_enrich)} books needing enrichment.")

    BATCH_SIZE = 50
    count = 0
    
    for book_model in books_to_enrich:
        try:
            book = book_model.to_book()
            enriched = enrich_single_book(book, classic_lookup)

            updated = BookModel.from_book(enriched)
            updated.id = book_model.id
            db.session.merge(updated)

            print(f"Enriched '{book.title}': author={enriched.author}, year={enriched.year}, language={enriched.language}, subjects={enriched.subjects}, genre={enriched.genre}, cover_url={enriched.cover_url}")
            count += 1
            
            if count % BATCH_SIZE == 0:
                db.session.commit()
                print(f"Committed {count} enriched books so far...")
        except Exception as e:
            print(f"Error enriching '{book_model.title}': {e}")
            db.session.rollback()
            continue

    try:
        db.session.commit()
        print("All enrichment changes committed successfully.")
    except Exception as e:
        db.session.rollback()
        print(f"Error committing enrichment changes: {e}")