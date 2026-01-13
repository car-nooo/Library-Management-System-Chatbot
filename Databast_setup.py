import sqlite3

def create_versatile_db():
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()
    
    # Creating the table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY,
            title TEXT,
            author TEXT,
            genre TEXT,
            status TEXT DEFAULT 'Available'
        )
    ''')

    # Expanded collection (Original + 30 New Books)
    books = [
        # --- Original 6 ---
        ('The Republic', 'Plato', 'Philosophy'),
        ('The Selfish Gene', 'Richard Dawkins', 'Science'),
        ('The Hobbit', 'J.R.R. Tolkien', 'Fantasy'),
        ('1984', 'George Orwell', 'Dystopian'),
        ('The Alchemist', 'Paulo Coelho', 'Adventure'),
        ('A Brief History of Mankind', 'Yuval Noah Harari', 'History'),
        
        # --- 30 New Additions ---
        ('Don Quixote', 'Miguel de Cervantes', 'Classic'),
        ('Pride and Prejudice', 'Jane Austen', 'Romance'),
        ('Moby Dick', 'Herman Melville', 'Adventure'),
        ('The Great Gatsby', 'F. Scott Fitzgerald', 'Classic'),
        ('War and Peace', 'Leo Tolstoy', 'Historical Fiction'),
        ('Brave New World', 'Aldous Huxley', 'Dystopian'),
        ('Ulysses', 'James Joyce', 'Modernist'),
        ('The Catcher in the Rye', 'J.D. Salinger', 'Fiction'),
        ('The Odyssey', 'Homer', 'Epic Poetry'),
        ('Crime and Punishment', 'Fyodor Dostoyevsky', 'Psychological Fiction'),
        ('Frankenstein', 'Mary Shelley', 'Horror'),
        ('The Grapes of Wrath', 'John Steinbeck', 'Classic'),
        ('One Hundred Years of Solitude', 'Gabriel Garcia Marquez', 'Magic Realism'),
        ('To Kill a Mockingbird', 'Harper Lee', 'Classic'),
        ('The Divine Comedy', 'Dante Alighieri', 'Epic Poetry'),
        ('Leaves of Grass', 'Walt Whitman', 'Poetry'),
        ('The Iliad', 'Homer', 'Epic Poetry'),
        ('Anna Karenina', 'Leo Tolstoy', 'Romance'),
        ('The Sound and the Fury', 'William Faulkner', 'Modernist'),
        ('Gullivers Travels', 'Jonathan Swift', 'Satire'),
        ('The Stranger', 'Albert Camus', 'Philosophical'),
        ('Fahrenheit 451', 'Ray Bradbury', 'Dystopian'),
        ('The Old Man and the Sea', 'Ernest Hemingway', 'Adventure'),
        ('Invisible Man', 'Ralph Ellison', 'Fiction'),
        ('The Trial', 'Franz Kafka', 'Philosophical'),
        ('Wuthering Heights', 'Emily Bronte', 'Romance'),
        ('Beloved', 'Toni Morrison', 'Historical Fiction'),
        ('The Picture of Dorian Gray', 'Oscar Wilde', 'Philosophical'),
        ('Middlemarch', 'George Eliot', 'Classic'),
        ('Heart of Darkness', 'Joseph Conrad', 'Novella')
    ]
    
    # Efficiently insert all books
    cursor.executemany('INSERT INTO books (title, author, genre) VALUES (?, ?, ?)', books)
    
    conn.commit()
    conn.close()
    print(f"Successfully added {len(books)} books to LibAssist Database!")

if __name__ == "__main__":
    create_versatile_db()