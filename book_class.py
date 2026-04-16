import re
import csv
from catalog_utilis import normalize_genres, normalize_subjects

class Book:
    def __init__(self, title, author="unknown", year="unknown",
                 language="unknown", genre=None, subjects=None, cover_url="unknown"):
        self.title = title
        self.author = author
        self.year = year
        self.language = language
        self.genre = set(genre) if genre else set()
        self.subjects = set(subjects) if subjects else set()
        self.cover_url = cover_url
        
        #normalize genre and subjects to sets
        if genre is None:
            self.genre = set()
        elif isinstance(genre, str):
            self.genre = {genre}
        elif isinstance(genre, (list, set)):
            self.genre = set(genre)
        else:
            raise TypeError(f"Invalid genre type: {type(genre)}")

        self.subjects = set(subjects) if subjects else set()
        
        self.cover_url = cover_url

    def __repr__(self):
        parts = [self.title]

        if self.author:
            parts.append(f"by {self.author}")

        if self.year:
            parts.append(f"({self.year})")
        
        if self.language:
            parts.append(f"[{self.language}]")
            
        if self.cover_url:
            parts.append(f"<Cover: {self.cover_url}>")

        genres = ", ".join(sorted(self.genre)) if isinstance(self.genre, set) else self.genre or "Uncategorized"
        return f"{self.title}" + \
            (f" by {self.author}" if self.author else "") + \
            (f" ({self.year})" if self.year else "") + \
            f" – {genres}"
            
            
            
            
   
    def to_dict(self):
        return {
            'title': self.title,
            'author': self.author,
            'year': self.year,
            'language': self.language,
            'genre': self.genre,
            'subjects': self.subjects,
            'cover_url': self.cover_url,
        } 
 

def load_book():
    books = []
    books.extend(parse_books("classic_books.csv", genre="Classic"))
    books.extend(parse_books("fantasy_books.csv", genre="Fantasy"))
    books.extend(parse_books("horror_books.csv", genre="Horror"))
    books.extend(parse_books("children_books.csv"))
    books.extend(parse_books("romance_books.csv", genre="Romance"))
    books.extend(parse_books("science_fiction_books.csv", genre="Science Fiction"))
    
    return books

def parse_books(input_filename, genre=None):
    books = []
    try:
        with open(input_filename, encoding='utf-8') as csvfile:
            reader = csv.reader(csvfile)
            for i, row in enumerate(reader): # enumerate to log each row for debugging
                if not row or len(row) < 2:
                    print(f"Skipping row {i} in {input_filename}: insufficient columns → {row}")
                    continue

                book = splitting(row, genre=genre)
                if book:
                    books.append(book)
                else:
                    print(f"Skipping row {i} in {input_filename}: could not parse → {row}")
        
        print(f"Parsed {len(books)} books from '{input_filename}'.")
        return books

    except FileNotFoundError:
        print(f"File '{input_filename}' does not exist.")
        return []
                   

def splitting(row, genre=None):
    try:
        # Always clean before parsing
        raw_title = clean_title(row[1])
        if not raw_title:
            return None

        # Full metadata: Title by Author (Year)
        match = re.match(r'^(.*?) by (.*?) \((.*?)\)$', raw_title)
        if match:
            return Book(
                title=match.group(1).strip(),
                author=match.group(2).strip(),
                year=normalize_year(match.group(3).strip()),
                genre={genre} if genre else set()
            )

        # Title + Author
        match = re.match(r'^(.*?) by (.*?)$', raw_title)
        if match:
            return Book(
                title=match.group(1).strip(),
                author=match.group(2).strip(),
                genre={genre} if genre else set()
            )

        # Title only
        return Book(title=raw_title, genre={genre} if genre else set())

    except Exception as e:
        print(f"Error parsing row {row}: {e}")
        return None


def write_books_to_csv(books, output_filename):
    try:
        with open(output_filename, 'w', encoding='utf-8', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=['Title', 'Author', 'Year', 'Language', 'Genre', 'Subjects'])
            writer.writeheader()
            for book in books:
                writer.writerow({
                    'Title': book.title,
                    'Author': book.author or '',
                    'Year': book.year or '',
                    'Language': book.language or '',
                    'Genre': ';'.join(book.genre) if book.genre else '',
                    'Subjects': ';'.join(book.subjects) if book.subjects else ''
                })
                
    except Exception as e:
        print(f"Error writing to '{output_filename}': {e}")


def clean_title(raw_title):
    # Normalize quotes and whitespace
    raw_title = raw_title.strip().strip('"').strip("'")
    raw_title = raw_title.replace("’", "'").replace("“", '"').replace("”", '"')
    raw_title = re.sub(r'\s+', ' ', raw_title)  # collapse multiple spaces
    return raw_title


def normalize_title(raw_title):
    # Aggressive normalization for deduplication keys
    raw_title = clean_title(raw_title)
    raw_title = re.sub(r'[^\w\s]', '', raw_title)  # remove punctuation
    return raw_title.lower().strip()


def normalize_year(year_str):
    if not year_str:
        return None
    if year_str.isdigit():
        return int(year_str)
    match = re.match(r'(\d+)(st|nd|rd|th) century BC', year_str)
    if match:
        return -(int(match.group(1)) * 100)
    return year_str
