"""Original sample databases for DBMS questions (SQL tasks are checked by running them on sqlite).

Four small schemas, written for this project (not the textbook's university schema). Each has deliberate
NULLs, duplicates and non-matching foreign keys so that NULL, DISTINCT, outer-join and GROUP BY traps are real.
`python -m scripts.gen.dbms.schemas` writes data/sql/<id>.sql for the app's SQL dojo.
"""
from __future__ import annotations

from pathlib import Path

SCHEMAS: dict[str, str] = {}

SCHEMAS["cafe"] = """
CREATE TABLE outlet (outlet_id INTEGER PRIMARY KEY, city TEXT NOT NULL, opened_year INTEGER);
CREATE TABLE staff (staff_id INTEGER PRIMARY KEY, name TEXT NOT NULL, outlet_id INTEGER REFERENCES outlet(outlet_id),
                    role TEXT, salary INTEGER, manager_id INTEGER REFERENCES staff(staff_id));
CREATE TABLE orders (order_id INTEGER PRIMARY KEY, outlet_id INTEGER REFERENCES outlet(outlet_id), order_date TEXT,
                     amount INTEGER, payment_mode TEXT);
INSERT INTO outlet VALUES (1,'Chennai',2019),(2,'Pune',2020),(3,'Kochi',2021),(4,'Indore',NULL);
INSERT INTO staff VALUES
 (1,'Asha',1,'manager',52000,NULL),(2,'Bilal',1,'barista',24000,1),(3,'Chitra',1,'barista',26000,1),
 (4,'Dev',2,'manager',50000,NULL),(5,'Esha',2,'barista',NULL,4),(6,'Farhan',2,'cashier',22000,4),
 (7,'Gauri',3,'manager',48000,NULL),(8,'Hari',3,'barista',25000,7),(9,'Isha',NULL,'trainee',15000,NULL);
INSERT INTO orders VALUES
 (101,1,'2026-01-03',450,'upi'),(102,1,'2026-01-03',120,'cash'),(103,2,'2026-01-04',300,'upi'),
 (104,2,'2026-01-05',NULL,'card'),(105,3,'2026-01-05',220,'upi'),(106,1,'2026-01-06',610,'card'),
 (107,3,'2026-01-07',90,'cash'),(108,2,'2026-01-07',300,'upi');
"""

SCHEMAS["league"] = """
CREATE TABLE team (team_id INTEGER PRIMARY KEY, name TEXT NOT NULL, city TEXT);
CREATE TABLE player (player_id INTEGER PRIMARY KEY, name TEXT NOT NULL, team_id INTEGER REFERENCES team(team_id),
                     role TEXT, age INTEGER);
CREATE TABLE match (match_id INTEGER PRIMARY KEY, home_team INTEGER REFERENCES team(team_id),
                    away_team INTEGER REFERENCES team(team_id), match_date TEXT, winner INTEGER);
CREATE TABLE score (match_id INTEGER REFERENCES match(match_id), player_id INTEGER REFERENCES player(player_id),
                    runs INTEGER, wickets INTEGER, PRIMARY KEY (match_id, player_id));
INSERT INTO team VALUES (1,'Harbour Hawks','Mumbai'),(2,'Deccan Owls','Hyderabad'),(3,'Ghat Tigers','Nashik'),(4,'Bay Sharks','Chennai');
INSERT INTO player VALUES
 (1,'Arjun',1,'batter',24),(2,'Bhavna',1,'bowler',27),(3,'Chetan',2,'batter',31),(4,'Divya',2,'allrounder',22),
 (5,'Eklavya',3,'bowler',29),(6,'Fatima',3,'batter',NULL),(7,'Gopal',NULL,'batter',19),(8,'Hema',1,'allrounder',25);
INSERT INTO match VALUES (1,1,2,'2026-03-01',1),(2,2,3,'2026-03-04',3),(3,3,1,'2026-03-08',NULL),(4,1,3,'2026-03-11',1);
INSERT INTO score VALUES
 (1,1,56,0),(1,2,4,3),(1,3,40,0),(1,4,12,2),(2,3,71,0),(2,4,0,1),(2,5,8,4),(2,6,33,0),
 (3,5,2,2),(3,6,45,0),(3,1,18,0),(3,8,22,1),(4,1,64,0),(4,8,30,2),(4,5,5,3);
"""

SCHEMAS["library"] = """
CREATE TABLE member (member_id INTEGER PRIMARY KEY, name TEXT NOT NULL, joined_year INTEGER, plan TEXT);
CREATE TABLE book (book_id INTEGER PRIMARY KEY, title TEXT NOT NULL, genre TEXT, pages INTEGER);
CREATE TABLE loan (loan_id INTEGER PRIMARY KEY, member_id INTEGER REFERENCES member(member_id),
                   book_id INTEGER REFERENCES book(book_id), loan_date TEXT, return_date TEXT);
INSERT INTO member VALUES (1,'Kavya',2022,'gold'),(2,'Liam',2023,'basic'),(3,'Meera',2021,'gold'),(4,'Nikhil',2024,NULL),(5,'Oviya',2023,'basic');
INSERT INTO book VALUES (1,'River Songs','poetry',120),(2,'Graph Walks','maths',340),(3,'Monsoon Diary','fiction',210),
 (4,'Tiny Data','maths',180),(5,'Salt Roads','fiction',NULL),(6,'Night Trains','fiction',260);
INSERT INTO loan VALUES (1,1,2,'2026-02-01','2026-02-10'),(2,1,3,'2026-02-03',NULL),(3,2,2,'2026-02-05','2026-02-12'),
 (4,3,6,'2026-02-06',NULL),(5,3,4,'2026-02-09','2026-02-15'),(6,5,3,'2026-02-11','2026-02-20'),(7,1,6,'2026-02-14',NULL);
"""

SCHEMAS["clinic"] = """
CREATE TABLE doctor (doctor_id INTEGER PRIMARY KEY, name TEXT NOT NULL, speciality TEXT, fee INTEGER);
CREATE TABLE patient (patient_id INTEGER PRIMARY KEY, name TEXT NOT NULL, city TEXT, birth_year INTEGER);
CREATE TABLE visit (visit_id INTEGER PRIMARY KEY, doctor_id INTEGER REFERENCES doctor(doctor_id),
                    patient_id INTEGER REFERENCES patient(patient_id), visit_date TEXT, paid INTEGER);
INSERT INTO doctor VALUES (1,'Dr Rao','cardiology',800),(2,'Dr Sen','dermatology',600),(3,'Dr Iyer','cardiology',900),(4,'Dr Khan','paediatrics',NULL);
INSERT INTO patient VALUES (1,'Anu','Chennai',1990),(2,'Babu','Madurai',1985),(3,'Chaya','Chennai',2001),(4,'Dinesh',NULL,1978),(5,'Elan','Salem',2010);
INSERT INTO visit VALUES (1,1,1,'2026-04-01',800),(2,2,1,'2026-04-02',600),(3,1,2,'2026-04-02',800),(4,3,3,'2026-04-03',NULL),
 (5,2,4,'2026-04-05',600),(6,1,1,'2026-04-07',800),(7,3,2,'2026-04-08',900);
"""

DESCRIBE = {  # table -> column list, for stems
    "cafe": "outlet(outlet_id, city, opened_year), staff(staff_id, name, outlet_id, role, salary, manager_id), orders(order_id, outlet_id, order_date, amount, payment_mode)",
    "league": "team(team_id, name, city), player(player_id, name, team_id, role, age), match(match_id, home_team, away_team, match_date, winner), score(match_id, player_id, runs, wickets)",
    "library": "member(member_id, name, joined_year, plan), book(book_id, title, genre, pages), loan(loan_id, member_id, book_id, loan_date, return_date)",
    "clinic": "doctor(doctor_id, name, speciality, fee), patient(patient_id, name, city, birth_year), visit(visit_id, doctor_id, patient_id, visit_date, paid)",
}


def write_all(out: Path = Path(__file__).resolve().parents[3] / "data" / "sql") -> None:
    out.mkdir(parents=True, exist_ok=True)
    for sid, sql in SCHEMAS.items():
        (out / f"{sid}.sql").write_text(sql.strip() + "\n", encoding="utf-8")


if __name__ == "__main__":
    write_all()
