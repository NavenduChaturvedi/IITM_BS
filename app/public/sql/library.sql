CREATE TABLE member (member_id INTEGER PRIMARY KEY, name TEXT NOT NULL, joined_year INTEGER, plan TEXT);
CREATE TABLE book (book_id INTEGER PRIMARY KEY, title TEXT NOT NULL, genre TEXT, pages INTEGER);
CREATE TABLE loan (loan_id INTEGER PRIMARY KEY, member_id INTEGER REFERENCES member(member_id),
                   book_id INTEGER REFERENCES book(book_id), loan_date TEXT, return_date TEXT);
INSERT INTO member VALUES (1,'Kavya',2022,'gold'),(2,'Liam',2023,'basic'),(3,'Meera',2021,'gold'),(4,'Nikhil',2024,NULL),(5,'Oviya',2023,'basic');
INSERT INTO book VALUES (1,'River Songs','poetry',120),(2,'Graph Walks','maths',340),(3,'Monsoon Diary','fiction',210),
 (4,'Tiny Data','maths',180),(5,'Salt Roads','fiction',NULL),(6,'Night Trains','fiction',260);
INSERT INTO loan VALUES (1,1,2,'2026-02-01','2026-02-10'),(2,1,3,'2026-02-03',NULL),(3,2,2,'2026-02-05','2026-02-12'),
 (4,3,6,'2026-02-06',NULL),(5,3,4,'2026-02-09','2026-02-15'),(6,5,3,'2026-02-11','2026-02-20'),(7,1,6,'2026-02-14',NULL);
