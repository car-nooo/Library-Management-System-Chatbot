import sqlite3
import os

# Set base path
BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, "library.db")

# Additional books to insert (from user-provided chunk)
more_books = [
    ('The Girl Who Played with Fire', 'Stieg Larsson', 'Mystery'), ('The Girl Who Kicked the Hornets Nest', 'Stieg Larsson', 'Mystery'),

        ('Gone Girl', 'Gillian Flynn', 'Thriller'), ('Sharp Objects', 'Gillian Flynn', 'Thriller'),

        ('Dark Places', 'Gillian Flynn', 'Thriller'), ('The Silent Patient', 'Alex Michaelides', 'Thriller'),

        ('The Maidens', 'Alex Michaelides', 'Thriller'), ('Verity', 'Colleen Hoover', 'Thriller'),

        ('It Ends with Us', 'Colleen Hoover', 'Romance'), ('Ugly Love', 'Colleen Hoover', 'Romance'),

        ('The Midnight Library', 'Matt Haig', 'Fiction'), ('The Seven Husbands of Evelyn Hugo', 'Taylor Jenkins Reid', 'Fiction'),

        ('Daisy Jones and The Six', 'Taylor Jenkins Reid', 'Fiction'), ('Circe', 'Madeline Miller', 'Fantasy'),

        ('The Song of Achilles', 'Madeline Miller', 'Romance'), ('Project Hail Mary', 'Andy Weir', 'Sci-Fi'),

        ('The Martian', 'Andy Weir', 'Sci-Fi'), ('Artemis', 'Andy Weir', 'Sci-Fi'),

        ('Ready Player One', 'Ernest Cline', 'Sci-Fi'), ('Dark Matter', 'Blake Crouch', 'Sci-Fi'),

        ('Recursion', 'Blake Crouch', 'Sci-Fi'), ('The Road', 'Cormac McCarthy', 'Post-Apocalyptic'),

        ('No Country for Old Men', 'Cormac McCarthy', 'Thriller'), ('The Goldfinch', 'Donna Tartt', 'Fiction'),

        ('The Secret History', 'Donna Tartt', 'Mystery'), ('Normal People', 'Sally Rooney', 'Fiction'),

        ('Conversations with Friends', 'Sally Rooney', 'Fiction'), ('The Overstory', 'Richard Powers', 'Fiction'),

        ('Cloud Cuckoo Land', 'Anthony Doerr', 'Fiction'), ('All the Light We Cannot See', 'Anthony Doerr', 'Historical Fiction'),

        ('The Nightingale', 'Kristin Hannah', 'Historical Fiction'), ('The Great Alone', 'Kristin Hannah', 'Fiction'),

        ('The Four Winds', 'Kristin Hannah', 'Historical Fiction'), ('A Man Called Ove', 'Fredrik Backman', 'Fiction'),

        ('Beartown', 'Fredrik Backman', 'Fiction'), ('Anxious People', 'Fredrik Backman', 'Fiction'),

        ('Eleanor Oliphant Is Completely Fine', 'Gail Honeyman', 'Fiction'), ('The Guest List', 'Lucy Foley', 'Mystery'),

        ('The Hunting Party', 'Lucy Foley', 'Mystery'), ('The Paris Apartment', 'Lucy Foley', 'Mystery'),

        ('The Sanatorium', 'Sarah Pearse', 'Mystery'), ('Big Little Lies', 'Liane Moriarty', 'Fiction'),

        ('The Husband’s Secret', 'Liane Moriarty', 'Fiction'), ('Nine Perfect Strangers', 'Liane Moriarty', 'Fiction'),

        ('Where the Crawdads Sing', 'Delia Owens', 'Mystery'), ('The Seven Deaths of Evelyn Hardcastle', 'Stuart Turton', 'Mystery'),

        ('The Devil and the Dark Water', 'Stuart Turton', 'Mystery'), ('Piranesi', 'Susanna Clarke', 'Fantasy'),

        ('Jonathan Strange & Mr Norrell', 'Susanna Clarke', 'Fantasy'), ('Room', 'Emma Donoghue', 'Drama'),

        ('Never Let Me Go', 'Kazuo Ishiguro', 'Sci-Fi'), ('Klara and the Sun', 'Kazuo Ishiguro', 'Sci-Fi'),

        ('The Remains of the Day', 'Kazuo Ishiguro', 'Fiction'), ('Shuggie Bain', 'Douglas Stuart', 'Fiction'),

        ('The Testaments', 'Margaret Atwood', 'Dystopian'), ('The Handmaid’s Tale', 'Margaret Atwood', 'Dystopian'),

        ('Lincoln in the Bardo', 'George Saunders', 'Fiction'), ('Tenth of December', 'George Saunders', 'Fiction'),

        ('Milkman', 'Anna Burns', 'Fiction'), ('The Sellout', 'Paul Beatty', 'Fiction'),

        ('A Brief History of Seven Killings', 'Marlon James', 'Fiction'), ('The Narrow Road to the Deep North', 'Richard Flanagan', 'Fiction'),

        ('The Luminaries', 'Eleanor Catton', 'Fiction'), ('The Sense of an Ending', 'Julian Barnes', 'Fiction'),

        ('The Finkler Question', 'Howard Jacobson', 'Fiction'), ('Wolf Hall', 'Hilary Mantel', 'Historical Fiction'),

        ('Bring Up the Bodies', 'Hilary Mantel', 'Historical Fiction'), ('The Mirror and the Light', 'Hilary Mantel', 'Historical Fiction'),

        ('The Gathering', 'Anne Enright', 'Fiction'), ('The Sea', 'John Banville', 'Fiction'),

        ('The Line of Beauty', 'Alan Hollinghurst', 'Fiction'), ('Vernon God Little', 'D.B.C. Pierre', 'Fiction'),

        ('Amsterdam', 'Ian McEwan', 'Fiction'), ('Atonement', 'Ian McEwan', 'Fiction'),

        ('Saturday', 'Ian McEwan', 'Fiction'), ('On Chesil Beach', 'Ian McEwan', 'Fiction'),

        ('Solar', 'Ian McEwan', 'Fiction'), ('Sweet Tooth', 'Ian McEwan', 'Fiction'),

        ('The Children Act', 'Ian McEwan', 'Fiction'), ('Nutshell', 'Ian McEwan', 'Fiction'),

        ('Machines Like Me', 'Ian McEwan', 'Fiction'), ('The Cockroach', 'Ian McEwan', 'Fiction'),

        ('Lessons', 'Ian McEwan', 'Fiction'), ('White Teeth', 'Zadie Smith', 'Fiction'),

        ('On Beauty', 'Zadie Smith', 'Fiction'), ('NW', 'Zadie Smith', 'Fiction'),

        ('Swing Time', 'Zadie Smith', 'Fiction'), ('Grand Union', 'Zadie Smith', 'Fiction'),

        ('The Fraud', 'Zadie Smith', 'Fiction'), ('The God of Small Things', 'Arundhati Roy', 'Fiction'),

        ('The Ministry of Utmost Happiness', 'Arundhati Roy', 'Fiction'), ('The White Tiger', 'Aravind Adiga', 'Fiction'),

        ('Last Man in Tower', 'Aravind Adiga', 'Fiction'), ('Selection Day', 'Aravind Adiga', 'Fiction'),

        ('Amnesty', 'Aravind Adiga', 'Fiction'), ('The Inheritance of Loss', 'Kiran Desai', 'Fiction'),

        ('Hullabaloo in the Guava Orchard', 'Kiran Desai', 'Fiction'), ('The Namesake', 'Jhumpa Lahiri', 'Fiction'),

        ('Unaccustomed Earth', 'Jhumpa Lahiri', 'Fiction'), ('The Lowland', 'Jhumpa Lahiri', 'Fiction'),

        ('Whereabouts', 'Jhumpa Lahiri', 'Fiction'), ('Interpretations of Maladies', 'Jhumpa Lahiri', 'Fiction'),

        ('The Interpreter of Maladies', 'Jhumpa Lahiri', 'Fiction'), ('The Lowland', 'Jhumpa Lahiri', 'Fiction'),


        # --- HISTORY & BIOGRAPHY (251-350) ---

        ('Team of Rivals', 'Doris Kearns Goodwin', 'History'), ('The Wright Brothers', 'David McCullough', 'History'),

        ('1776', 'David McCullough', 'History'), ('John Adams', 'David McCullough', 'Biography'),

        ('Truman', 'David McCullough', 'Biography'), ('Alexander Hamilton', 'Ron Chernow', 'Biography'),

        ('Grant', 'Ron Chernow', 'Biography'), ('Washington: A Life', 'Ron Chernow', 'Biography'),

        ('Titan: The Life of John D. Rockefeller', 'Ron Chernow', 'Biography'), ('The House of Morgan', 'Ron Chernow', 'History'),

        ('Leonardo da Vinci', 'Walter Isaacson', 'Biography'), ('Benjamin Franklin', 'Walter Isaacson', 'Biography'),

        ('Einstein: His Life and Universe', 'Walter Isaacson', 'Biography'), ('Kissinger: A Biography', 'Walter Isaacson', 'Biography'),

        ('The Code Breaker', 'Walter Isaacson', 'Biography'), ('Elon Musk', 'Walter Isaacson', 'Biography'),

        ('Becoming', 'Michelle Obama', 'Biography'), ('A Promised Land', 'Barack Obama', 'Biography'),

        ('Dreams from My Father', 'Barack Obama', 'Biography'), ('The Audacity of Hope', 'Barack Obama', 'Biography'),

        ('Born a Crime', 'Trevor Noah', 'Biography'), ('Educated', 'Tara Westover', 'Biography'),

        ('Hillbilly Elegy', 'J.D. Vance', 'Biography'), ('The Glass Castle', 'Jeannette Walls', 'Biography'),

        ('Wild', 'Cheryl Strayed', 'Biography'), ('Eat Pray Love', 'Elizabeth Gilbert', 'Biography'),

        ('The Diary of a Young Girl', 'Anne Frank', 'History'), ('Night', 'Elie Wiesel', 'History'),

        ('The Hiding Place', 'Corrie ten Boom', 'History'), ('Unbroken', 'Laura Hillenbrand', 'Biography'),

        ('Seabiscuit', 'Laura Hillenbrand', 'History'), ('The Immortal Life of Henrietta Lacks', 'Rebecca Skloot', 'Science'),

        ('Killers of the Flower Moon', 'David Grann', 'History'), ('The Lost City of Z', 'David Grann', 'History'),

        ('The Wager', 'David Grann', 'History'), ('Devil in the White City', 'Erik Larson', 'History'),

        ('In the Garden of Beasts', 'Erik Larson', 'History'), ('The Splendid and the Vile', 'Erik Larson', 'History'),

        ('Dead Wake', 'Erik Larson', 'History'), ('Isaac’s Storm', 'Erik Larson', 'History'),

        ('The Guns of August', 'Barbara Tuchman', 'History'), ('A Distant Mirror', 'Barbara Tuchman', 'History'),

        ('The March of Folly', 'Barbara Tuchman', 'History'), ('The Zimmermann Telegram', 'Barbara Tuchman', 'History'),

        ('The Rise and Fall of the Third Reich', 'William L. Shirer', 'History'), ('Berlin Diary', 'William L. Shirer', 'History'),

        ('Citizens', 'Simon Schama', 'History'), ('The Embarrassment of Riches', 'Simon Schama', 'History'),

        ('The Story of the Jews', 'Simon Schama', 'History'), ('A History of Britain', 'Simon Schama', 'History'),

        ('The Silk Roads', 'Peter Frankopan', 'History'), ('The New Silk Roads', 'Peter Frankopan', 'History'),

        ('The First Crusade', 'Peter Frankopan', 'History'), ('SPQR', 'Mary Beard', 'History'),

        # --- SELF-HELP & PSYCHOLOGY (351-430) ---

        ('The 7 Habits of Highly Effective People', 'Stephen Covey', 'Self-Help'), ('How to Win Friends and Influence People', 'Dale Carnegie', 'Self-Help'),

        ('Think and Grow Rich', 'Napoleon Hill', 'Self-Help'), ('Awaken the Giant Within', 'Tony Robbins', 'Self-Help'),

        ('The Power of Now', 'Eckhart Tolle', 'Self-Help'), ('A New Earth', 'Eckhart Tolle', 'Self-Help'),

        ('The Four Agreements', 'Don Miguel Ruiz', 'Self-Help'), ('The Secret', 'Rhonda Byrne', 'Self-Help'),

        ('Man’s Search for Meaning', 'Viktor Frankl', 'Psychology'), ('Daring Greatly', 'Brene Brown', 'Self-Help'),

        ('The Gifts of Imperfection', 'Brene Brown', 'Self-Help'), ('Rising Strong', 'Brene Brown', 'Self-Help'),

        ('Braving the Wilderness', 'Brene Brown', 'Self-Help'), ('Dare to Lead', 'Brene Brown', 'Self-Help'),

        ('Quiet: The Power of Introverts', 'Susan Cain', 'Psychology'), ('Flow', 'Mihaly Csikszentmihalyi', 'Psychology'),

        ('Grit', 'Angela Duckworth', 'Psychology'), ('Mindset', 'Carol Dweck', 'Psychology'),

        ('Drive', 'Daniel Pink', 'Psychology'), ('When', 'Daniel Pink', 'Psychology'),

        ('To Sell Is Human', 'Daniel Pink', 'Business'), ('Start with Why', 'Simon Sinek', 'Business'),

        ('Leaders Eat Last', 'Simon Sinek', 'Business'), ('Find Your Why', 'Simon Sinek', 'Business'),

        ('The Infinite Game', 'Simon Sinek', 'Business'), ('The 5 AM Club', 'Robin Sharma', 'Self-Help'),

        ('The Monk Who Sold His Ferrari', 'Robin Sharma', 'Self-Help'), ('The 5 Second Rule', 'Mel Robbins', 'Self-Help'),

        ('The High 5 Habit', 'Mel Robbins', 'Self-Help'), ('Can’t Hurt Me', 'David Goggins', 'Biography'),

        ('Never Finished', 'David Goggins', 'Biography'), ('Extreme Ownership', 'Jocko Willink', 'Business'),

        ('The Dichotomy of Leadership', 'Jocko Willink', 'Business'), ('The Obstacle Is the Way', 'Ryan Holiday', 'Philosophy'),

        ('Ego Is the Enemy', 'Ryan Holiday', 'Philosophy'), ('Stillness Is the Key', 'Ryan Holiday', 'Philosophy'),

        ('The Daily Stoic', 'Ryan Holiday', 'Philosophy'), ('Discipline Is Destiny', 'Ryan Holiday', 'Philosophy'),

        ('Courage Is Calling', 'Ryan Holiday', 'Philosophy'), ('Right Thing, Right Now', 'Ryan Holiday', 'Philosophy'),

        ('Lives of the Stoics', 'Ryan Holiday', 'Philosophy'), ('Big Magic', 'Elizabeth Gilbert', 'Self-Help'),

        ('The Artist’s Way', 'Julia Cameron', 'Self-Help'), ('Show Your Work!', 'Austin Kleon', 'Productivity'),

        ('Keep Going', 'Austin Kleon', 'Productivity'), ('Steal Like an Artist', 'Austin Kleon', 'Productivity'),

        ('Essentialism', 'Greg McKeown', 'Productivity'), ('Effortless', 'Greg McKeown', 'Productivity'),

        ('Deep Work', 'Cal Newport', 'Productivity'), ('Digital Minimalism', 'Cal Newport', 'Productivity'),

        ('So Good They Can’t Ignore You', 'Cal Newport', 'Productivity'), ('A World Without Email', 'Cal Newport', 'Productivity'),

        ('Make Time', 'Jake Knapp', 'Productivity'), ('The War of Art', 'Steven Pressfield', 'Self-Help'),

        ('Turning Pro', 'Steven Pressfield', 'Self-Help'), ('Do the Work', 'Steven Pressfield', 'Self-Help'),

        ('Resistance', 'Steven Pressfield', 'Self-Help'), ('The 4-Hour Workweek', 'Tim Ferriss', 'Productivity'),

        ('The 4-Hour Body', 'Tim Ferriss', 'Health'), ('The 4-Hour Chef', 'Tim Ferriss', 'Health'),

        ('Tools of Titans', 'Tim Ferriss', 'Self-Help'), ('Tribe of Mentors', 'Tim Ferriss', 'Self-Help'),

        ('Everything Is F*cked', 'Mark Manson', 'Self-Help'), ('The Subtle Art of Not Giving a F*ck', 'Mark Manson', 'Self-Help'),

        ('Models', 'Mark Manson', 'Self-Help'), ('Love Yourself Like Your Life Depends on It', 'Kamal Ravikant', 'Self-Help'),

        ('Rebirth', 'Kamal Ravikant', 'Fiction'), ('Live Your Truth', 'Kamal Ravikant', 'Self-Help'),

        ('Indistractable', 'Nir Eyal', 'Productivity'), ('Hooked', 'Nir Eyal', 'Business'),

        ('Barking Up the Wrong Tree', 'Eric Barker', 'Psychology'), ('Plays Well with Others', 'Eric Barker', 'Psychology'),

        ('Predictably Irrational', 'Dan Ariely', 'Psychology'), ('The Upside of Irrationality', 'Dan Ariely', 'Psychology'),

        ('The Honest Truth About Dishonesty', 'Dan Ariely', 'Psychology'), ('Dollars and Sense', 'Dan Ariely', 'Economics'),

        ('Misbehaving', 'Richard Thaler', 'Economics'), ('Nudge', 'Richard Thaler', 'Economics'),

        ('Scarcity', 'Sendhil Mullainathan', 'Psychology'), ('Range', 'David Epstein', 'Psychology'),


        # --- FANTASY & SCI-FI (431-510) ---

        ('The Fellowship of the Ring', 'J.R.R. Tolkien', 'Fantasy'), ('The Two Towers', 'J.R.R. Tolkien', 'Fantasy'),

        ('The Return of the King', 'J.R.R. Tolkien', 'Fantasy'), ('The Silmarillion', 'J.R.R. Tolkien', 'Fantasy'),

        ('Harry Potter and the Sorcerers Stone', 'J.K. Rowling', 'Fantasy'), ('Harry Potter and the Chamber of Secrets', 'J.K. Rowling', 'Fantasy'),

        ('Harry Potter and the Prisoner of Azkaban', 'J.K. Rowling', 'Fantasy'), ('Harry Potter and the Goblet of Fire', 'J.K. Rowling', 'Fantasy'),

        ('Harry Potter and the Order of the Phoenix', 'J.K. Rowling', 'Fantasy'), ('Harry Potter and the Half-Blood Prince', 'J.K. Rowling', 'Fantasy'),

        ('Harry Potter and the Deathly Hallows', 'J.K. Rowling', 'Fantasy'), ('A Clash of Kings', 'George R.R. Martin', 'Fantasy'),

        ('A Storm of Swords', 'George R.R. Martin', 'Fantasy'), ('A Feast for Crows', 'George R.R. Martin', 'Fantasy'),

        ('A Dance with Dragons', 'George R.R. Martin', 'Fantasy'), ('The Way of Kings', 'Brandon Sanderson', 'Fantasy'),

        ('Words of Radiance', 'Brandon Sanderson', 'Fantasy'), ('Oathbringer', 'Brandon Sanderson', 'Fantasy'),

        ('Rhythm of War', 'Brandon Sanderson', 'Fantasy'), ('Mistborn: The Final Empire', 'Brandon Sanderson', 'Fantasy'),

        ('The Well of Ascension', 'Brandon Sanderson', 'Fantasy'), ('The Hero of Ages', 'Brandon Sanderson', 'Fantasy'),

        ('The Alloy of Law', 'Brandon Sanderson', 'Fantasy'), ('Shadows of Self', 'Brandon Sanderson', 'Fantasy'),

        ('The Bands of Mourning', 'Brandon Sanderson', 'Fantasy'), ('The Lost Metal', 'Brandon Sanderson', 'Fantasy'),

        ('The Blade Itself', 'Joe Abercrombie', 'Fantasy'), ('Before They are Hanged', 'Joe Abercrombie', 'Fantasy'),

        ('Last Argument of Kings', 'Joe Abercrombie', 'Fantasy'), ('Best Served Cold', 'Joe Abercrombie', 'Fantasy'),

        ('The Heroes', 'Joe Abercrombie', 'Fantasy'), ('Red Country', 'Joe Abercrombie', 'Fantasy'),

        ('A Little Hatred', 'Joe Abercrombie', 'Fantasy'), ('The Trouble with Peace', 'Joe Abercrombie', 'Fantasy'),

        ('The Wisdom of Crowds', 'Joe Abercrombie', 'Fantasy'), ('Dune', 'Frank Herbert', 'Sci-Fi'),

        ('Dune Messiah', 'Frank Herbert', 'Sci-Fi'), ('Children of Dune', 'Frank Herbert', 'Sci-Fi'),

        ('God Emperor of Dune', 'Frank Herbert', 'Sci-Fi'), ('Heretics of Dune', 'Frank Herbert', 'Sci-Fi'),

        ('Chapterhouse: Dune', 'Frank Herbert', 'Sci-Fi'), ('Foundation', 'Isaac Asimov', 'Sci-Fi'),

        ('Foundation and Empire', 'Isaac Asimov', 'Sci-Fi'), ('Second Foundation', 'Isaac Asimov', 'Sci-Fi'),

        ('Foundations Edge', 'Isaac Asimov', 'Sci-Fi'), ('Foundation and Earth', 'Isaac Asimov', 'Sci-Fi'),

        ('Prelude to Foundation', 'Isaac Asimov', 'Sci-Fi'), ('Forward the Foundation', 'Isaac Asimov', 'Sci-Fi'),

        ('I, Robot', 'Isaac Asimov', 'Sci-Fi'), ('The Caves of Steel', 'Isaac Asimov', 'Sci-Fi'),

        ('The Naked Sun', 'Isaac Asimov', 'Sci-Fi'), ('The Robots of Dawn', 'Isaac Asimov', 'Sci-Fi'),

        ('Robots and Empire', 'Isaac Asimov', 'Sci-Fi'), ('Neuromancer', 'William Gibson', 'Sci-Fi'),

        ('Count Zero', 'William Gibson', 'Sci-Fi'), ('Mona Lisa Overdrive', 'William Gibson', 'Sci-Fi'),

        ('Snow Crash', 'Neal Stephenson', 'Sci-Fi'), ('The Diamond Age', 'Neal Stephenson', 'Sci-Fi'),

        ('Anathem', 'Neal Stephenson', 'Sci-Fi'), ('Seveneves', 'Neal Stephenson', 'Sci-Fi'),

        ('Cryptonomicon', 'Neal Stephenson', 'Sci-Fi'), ('Hyperion', 'Dan Simmons', 'Sci-Fi'),

        ('The Fall of Hyperion', 'Dan Simmons', 'Sci-Fi'), ('Endymion', 'Dan Simmons', 'Sci-Fi'),

        ('The Rise of Endymion', 'Dan Simmons', 'Sci-Fi'), ('The Left Hand of Darkness', 'Ursula K. Le Guin', 'Sci-Fi'),

        ('The Dispossessed', 'Ursula K. Le Guin', 'Sci-Fi'), ('A Wizard of Earthsea', 'Ursula K. Le Guin', 'Fantasy'),

        ('The Tombs of Atuan', 'Ursula K. Le Guin', 'Fantasy'), ('The Farthest Shore', 'Ursula K. Le Guin', 'Fantasy'),

        ('Tehanu', 'Ursula K. Le Guin', 'Fantasy'), ('Tales from Earthsea', 'Ursula K. Le Guin', 'Fantasy'),

        ('The Other Wind', 'Ursula K. Le Guin', 'Fantasy'), ('Ender’s Game', 'Orson Scott Card', 'Sci-Fi'),

        ('Speaker for the Dead', 'Orson Scott Card', 'Sci-Fi'), ('Xenocide', 'Orson Scott Card', 'Sci-Fi'),

        ('Children of the Mind', 'Orson Scott Card', 'Sci-Fi'), ('Ender’s Shadow', 'Orson Scott Card', 'Sci-Fi'),

        ('Shadow of the Hegemon', 'Orson Scott Card', 'Sci-Fi'), ('Shadow Puppets', 'Orson Scott Card', 'Sci-Fi')

]


def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    added = 0
    for title, author, genre in more_books:
        cur.execute("INSERT INTO books (title, author, genre) SELECT ?, ?, ? WHERE NOT EXISTS (SELECT 1 FROM books WHERE title = ?)", (title, author, genre, title))
    conn.commit()

    cur.execute('SELECT COUNT(*) FROM books')
    total = cur.fetchone()[0]
    conn.close()
    print(f"✅ After appending, total books in DB: {total}")


if __name__ == '__main__':
    main()
