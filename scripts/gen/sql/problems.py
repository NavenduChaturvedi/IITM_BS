"""SQL practice (D49): 8 sets of write-a-query problems on the four original sample databases (scripts/gen/dbms/schemas.py).

Each problem: (schema, task, reference query, difficulty, trap or None). The task names the output columns in order and,
when the order matters, the sort; grading compares result sets on the sample data (order only when ORDER BY is asked).
Written for this project; the data has deliberate NULLs and unmatched keys so the classic traps are real.
"""
from __future__ import annotations

# set -> (title, topic id, topic name, problems)
SETS: dict[int, tuple[str, str, str, list[tuple[str, str, str, str, str | None]]]] = {}

SETS[1] = ("SELECT, WHERE, ORDER BY, DISTINCT, LIMIT", "sql-select", "filtering, sorting and limiting rows", [
    ("cafe", "List the name and salary of every barista whose salary is recorded, highest salary first.",
     "SELECT name, salary FROM staff WHERE role = 'barista' AND salary IS NOT NULL ORDER BY salary DESC", "easy",
     "a barista with a NULL salary must be left out"),
    ("league", "List each distinct player role once, in alphabetical order.",
     "SELECT DISTINCT role FROM player ORDER BY role", "easy", None),
    ("library", "List the titles of fiction books that have more than 200 pages.",
     "SELECT title FROM book WHERE genre = 'fiction' AND pages > 200", "easy", "a book with unknown pages is not 'more than 200'"),
    ("clinic", "Show the name and fee of the two doctors with the highest fees, highest first.",
     "SELECT name, fee FROM doctor WHERE fee IS NOT NULL ORDER BY fee DESC LIMIT 2", "easy", None),
    ("cafe", "List the order_id and amount of every UPI order placed on or after 2026-01-05.",
     "SELECT order_id, amount FROM orders WHERE payment_mode = 'upi' AND order_date >= '2026-01-05'", "easy",
     "dates are stored as 'YYYY-MM-DD' text, so string comparison works"),
    ("league", "List the names of players aged 22 to 27 (both included), youngest first; break ties by name.",
     "SELECT name FROM player WHERE age BETWEEN 22 AND 27 ORDER BY age, name", "medium", "BETWEEN includes both ends"),
    ("library", "List every member's name and joined_year, most recent joiners first; break ties by name.",
     "SELECT name, joined_year FROM member ORDER BY joined_year DESC, name", "easy", None),
    ("clinic", "List the names of patients whose city starts with the letter C.",
     "SELECT name FROM patient WHERE city LIKE 'C%'", "easy", None),
])

SETS[2] = ("NULLs, IN, LIKE, CASE and expressions", "sql-nulls", "NULL handling, IN/LIKE, CASE and computed columns", [
    ("cafe", "List the names of staff members who have no manager recorded.",
     "SELECT name FROM staff WHERE manager_id IS NULL", "easy", "use IS NULL: '= NULL' is never true"),
    ("library", "List the loan_id and book_id of every loan that has not been returned yet (no return date).",
     "SELECT loan_id, book_id FROM loan WHERE return_date IS NULL", "easy", "use IS NULL, not = NULL"),
    ("clinic", "List the names of patients who are not from Chennai, including patients whose city is unknown.",
     "SELECT name FROM patient WHERE city <> 'Chennai' OR city IS NULL", "medium", "city <> 'Chennai' is unknown (not true) when city is NULL"),
    ("league", "List the name and age of batters and allrounders who are younger than 25.",
     "SELECT name, age FROM player WHERE role IN ('batter', 'allrounder') AND age < 25", "easy", None),
    ("cafe", "For every card payment, show the order_id and the amount with 18% tax added, rounded to 2 decimals (use ROUND(amount * 1.18, 2)).",
     "SELECT order_id, ROUND(amount * 1.18, 2) FROM orders WHERE payment_mode = 'card'", "medium", "arithmetic on a NULL amount gives NULL"),
    ("clinic", "Show every doctor's name and fee, showing 0 when the fee is missing; cheapest first, ties by name.",
     "SELECT name, COALESCE(fee, 0) AS fee FROM doctor ORDER BY COALESCE(fee, 0), name", "medium", "COALESCE replaces NULL"),
    ("library", "Show each member's name and a label: 'premium' for the gold plan, 'standard' for anything else (including no plan).",
     "SELECT name, CASE WHEN plan = 'gold' THEN 'premium' ELSE 'standard' END FROM member", "medium", "a NULL plan must fall into ELSE"),
    ("cafe", "List the names of staff whose name ends with the letter a.",
     "SELECT name FROM staff WHERE name LIKE '%a'", "easy", None),
])

SETS[3] = ("Aggregates and GROUP BY", "sql-group-by", "COUNT, SUM, AVG, MAX with GROUP BY", [
    ("cafe", "For each payment_mode, show the payment_mode, the number of orders (count every order, even one with no amount) and the total amount.",
     "SELECT payment_mode, COUNT(*), SUM(amount) FROM orders GROUP BY payment_mode", "medium", "COUNT(*) counts the NULL-amount order; COUNT(amount) would not"),
    ("cafe", "For each role, show the role and the average salary (AVG over recorded salaries).",
     "SELECT role, AVG(salary) FROM staff GROUP BY role", "easy", "AVG skips NULLs"),
    ("league", "For each team_id that has at least one player, show the team_id and its number of players (players with no team are not counted).",
     "SELECT team_id, COUNT(*) FROM player WHERE team_id IS NOT NULL GROUP BY team_id", "easy", None),
    ("library", "For each member_id that has loans, show member_id and its number of loans, most loans first, ties by member_id.",
     "SELECT member_id, COUNT(*) AS n FROM loan GROUP BY member_id ORDER BY n DESC, member_id", "medium", None),
    ("clinic", "For each doctor_id that has visits, show doctor_id and the total amount paid.",
     "SELECT doctor_id, SUM(paid) FROM visit GROUP BY doctor_id", "easy", "SUM ignores the unpaid (NULL) visit"),
    ("league", "For each match_id, show match_id and the highest runs scored by one player in that match.",
     "SELECT match_id, MAX(runs) FROM score GROUP BY match_id", "easy", None),
    ("cafe", "For each outlet_id that has orders, show outlet_id and how many different payment modes were used there.",
     "SELECT outlet_id, COUNT(DISTINCT payment_mode) FROM orders GROUP BY outlet_id", "medium", "COUNT(DISTINCT ...) counts each mode once"),
    ("library", "For each genre, show the genre, the number of books and the average page count (AVG over known page counts).",
     "SELECT genre, COUNT(*), AVG(pages) FROM book GROUP BY genre", "medium", "the average skips the book with unknown pages, the count does not"),
])

SETS[4] = ("HAVING", "sql-having", "filtering groups with HAVING (vs WHERE)", [
    ("clinic", "Show patient_id and number of visits for patients who visited more than once.",
     "SELECT patient_id, COUNT(*) FROM visit GROUP BY patient_id HAVING COUNT(*) > 1", "easy", None),
    ("league", "Show player_id and total runs (across all matches) for players whose total is more than 60.",
     "SELECT player_id, SUM(runs) FROM score GROUP BY player_id HAVING SUM(runs) > 60", "medium", "filter the SUM with HAVING, not WHERE"),
    ("cafe", "Show outlet_id and total order amount for outlets whose total is at least 600.",
     "SELECT outlet_id, SUM(amount) FROM orders GROUP BY outlet_id HAVING SUM(amount) >= 600", "easy", None),
    ("library", "List the genres that have more than one book with over 150 pages.",
     "SELECT genre FROM book WHERE pages > 150 GROUP BY genre HAVING COUNT(*) > 1", "hard", "the page filter is a row condition (WHERE); the count is a group condition (HAVING)"),
    ("league", "List the match_ids in which the total wickets taken is at least 5.",
     "SELECT match_id FROM score GROUP BY match_id HAVING SUM(wickets) >= 5", "medium", None),
    ("cafe", "For roles with more than one staff member, show the role and average recorded salary, highest average first.",
     "SELECT role, AVG(salary) AS a FROM staff GROUP BY role HAVING COUNT(*) > 1 ORDER BY a DESC", "medium", None),
    ("clinic", "List the cities (ignoring unknown cities) that have at least 2 patients.",
     "SELECT city FROM patient WHERE city IS NOT NULL GROUP BY city HAVING COUNT(*) >= 2", "easy", None),
    ("library", "List the member_ids of members who borrowed at least 2 different books.",
     "SELECT member_id FROM loan GROUP BY member_id HAVING COUNT(DISTINCT book_id) >= 2", "medium", "count distinct books, not loans"),
])

SETS[5] = ("Joins (inner and self)", "sql-joins", "inner joins across 2-3 tables and self joins", [
    ("cafe", "Show each staff member's name and the city of their outlet (staff without an outlet are left out).",
     "SELECT s.name, o.city FROM staff s JOIN outlet o ON s.outlet_id = o.outlet_id", "easy", None),
    ("cafe", "Show each staff member's name next to their manager's name (only staff who have a manager).",
     "SELECT e.name, m.name FROM staff e JOIN staff m ON e.manager_id = m.staff_id", "medium", "join the table to itself with two aliases"),
    ("library", "For every loan, show the member's name and the book's title.",
     "SELECT m.name, b.title FROM loan l JOIN member m ON l.member_id = m.member_id JOIN book b ON l.book_id = b.book_id", "medium", None),
    ("clinic", "For every cardiology visit, show visit_id, the patient's name and the doctor's name.",
     "SELECT v.visit_id, p.name, d.name FROM visit v JOIN patient p ON v.patient_id = p.patient_id JOIN doctor d ON v.doctor_id = d.doctor_id WHERE d.speciality = 'cardiology'", "medium", None),
    ("league", "For every match that has a winner, show match_id and the winning team's name.",
     "SELECT m.match_id, t.name FROM match m JOIN team t ON m.winner = t.team_id", "easy", None),
    ("league", "Show player name, match_id and runs for every innings of 50 or more runs.",
     "SELECT p.name, s.match_id, s.runs FROM score s JOIN player p ON s.player_id = p.player_id WHERE s.runs >= 50", "easy", None),
    ("cafe", "For each outlet city that has at least one order, show the city and its total order amount, highest total first.",
     "SELECT o.city, SUM(r.amount) AS t FROM outlet o JOIN orders r ON r.outlet_id = o.outlet_id GROUP BY o.city ORDER BY t DESC", "medium", None),
    ("clinic", "List the names of patients who have visited Dr Rao, each name once.",
     "SELECT DISTINCT p.name FROM visit v JOIN patient p ON v.patient_id = p.patient_id JOIN doctor d ON v.doctor_id = d.doctor_id WHERE d.name = 'Dr Rao'", "medium", "a patient who visited twice must appear once"),
])

SETS[6] = ("Outer joins and 'never' questions", "sql-outer-joins", "LEFT JOIN, counting zeros, anti-joins", [
    ("league", "Show every team's name and its number of players, including teams with no players (show 0).",
     "SELECT t.name, COUNT(p.player_id) FROM team t LEFT JOIN player p ON p.team_id = t.team_id GROUP BY t.team_id, t.name", "medium", "COUNT(*) would give 1 for a team with no players"),
    ("library", "List the names of members who have never borrowed a book.",
     "SELECT m.name FROM member m LEFT JOIN loan l ON l.member_id = m.member_id WHERE l.loan_id IS NULL", "medium", None),
    ("library", "List the titles of books that have never been loaned.",
     "SELECT b.title FROM book b LEFT JOIN loan l ON l.book_id = b.book_id WHERE l.loan_id IS NULL", "medium", None),
    ("cafe", "Show every outlet's city and its number of orders, including outlets with no orders (show 0).",
     "SELECT o.city, COUNT(r.order_id) FROM outlet o LEFT JOIN orders r ON r.outlet_id = o.outlet_id GROUP BY o.outlet_id, o.city", "medium", "count a column from the right table"),
    ("clinic", "Show every doctor's name and the total amount paid for their visits, showing 0 when there is nothing.",
     "SELECT d.name, COALESCE(SUM(v.paid), 0) FROM doctor d LEFT JOIN visit v ON v.doctor_id = d.doctor_id GROUP BY d.doctor_id, d.name", "hard", "SUM over no rows is NULL: wrap it in COALESCE"),
    ("league", "List the names of teams that have not played any match, home or away.",
     "SELECT name FROM team WHERE team_id NOT IN (SELECT home_team FROM match UNION SELECT away_team FROM match)", "medium", "check both home and away"),
    ("cafe", "Show every staff member's name and their outlet's city; staff without an outlet still appear (with NULL city).",
     "SELECT s.name, o.city FROM staff s LEFT JOIN outlet o ON s.outlet_id = o.outlet_id", "easy", None),
    ("clinic", "List the names of patients who have no visits.",
     "SELECT p.name FROM patient p LEFT JOIN visit v ON v.patient_id = p.patient_id WHERE v.visit_id IS NULL", "medium", None),
])

SETS[7] = ("Subqueries", "sql-subqueries", "IN / EXISTS / scalar and correlated subqueries", [
    ("cafe", "List the names of staff earning more than the average of all recorded salaries.",
     "SELECT name FROM staff WHERE salary > (SELECT AVG(salary) FROM staff)", "medium", None),
    ("library", "List the titles of books longer than the average page count of all books (average over known page counts).",
     "SELECT title FROM book WHERE pages > (SELECT AVG(pages) FROM book)", "medium", None),
    ("clinic", "List the names of doctors who have at least one visit with no payment recorded.",
     "SELECT name FROM doctor d WHERE EXISTS (SELECT 1 FROM visit v WHERE v.doctor_id = d.doctor_id AND v.paid IS NULL)", "medium", None),
    ("league", "Show the name of the player (or players, if tied) with the highest total runs across all matches.",
     "SELECT p.name FROM player p JOIN score s ON s.player_id = p.player_id GROUP BY p.player_id, p.name HAVING SUM(s.runs) = (SELECT MAX(t) FROM (SELECT SUM(runs) AS t FROM score GROUP BY player_id))", "hard", None),
    ("cafe", "List order_id and amount of every order whose amount is greater than the average amount of orders at the same outlet.",
     "SELECT order_id, amount FROM orders o WHERE amount > (SELECT AVG(amount) FROM orders i WHERE i.outlet_id = o.outlet_id)", "hard", "correlated subquery: the average is per outlet"),
    ("library", "List the names of members who have borrowed at least one maths book, each once.",
     "SELECT name FROM member WHERE member_id IN (SELECT l.member_id FROM loan l JOIN book b ON b.book_id = l.book_id WHERE b.genre = 'maths')", "medium", None),
    ("clinic", "List the names of patients who have at least one visit and whose every visit was with a cardiologist.",
     "SELECT p.name FROM patient p WHERE EXISTS (SELECT 1 FROM visit v WHERE v.patient_id = p.patient_id) AND NOT EXISTS (SELECT 1 FROM visit v JOIN doctor d ON d.doctor_id = v.doctor_id WHERE v.patient_id = p.patient_id AND d.speciality <> 'cardiology')", "hard", "'every' = no visit that is not cardiology"),
    ("league", "List the names of teams that have never won a match.",
     "SELECT name FROM team WHERE team_id NOT IN (SELECT winner FROM match WHERE winner IS NOT NULL)", "hard", "NOT IN over a list containing NULL returns no rows: the match with no recorded winner has winner = NULL"),
])

SETS[8] = ("Set operations and mixed practice", "sql-set-ops", "UNION / INTERSECT / EXCEPT and multi-step queries", [
    ("clinic", "List every name in the clinic database, doctors and patients together, with no duplicates.",
     "SELECT name FROM doctor UNION SELECT name FROM patient", "easy", None),
    ("library", "List the book_ids borrowed by both member 1 and member 3.",
     "SELECT book_id FROM loan WHERE member_id = 1 INTERSECT SELECT book_id FROM loan WHERE member_id = 3", "easy", None),
    ("league", "List the player_ids of players who scored runs (more than 0) in some match but never took a wicket in any match.",
     "SELECT player_id FROM score WHERE runs > 0 EXCEPT SELECT player_id FROM score WHERE wickets > 0", "medium", None),
    ("cafe", "List the cities of outlets where no staff member works.",
     "SELECT city FROM outlet WHERE outlet_id NOT IN (SELECT outlet_id FROM staff WHERE outlet_id IS NOT NULL)", "medium", "the staff member with no outlet has a NULL outlet_id"),
    ("clinic", "For each speciality with at least one visit, show the speciality and the number of different patients seen.",
     "SELECT d.speciality, COUNT(DISTINCT v.patient_id) FROM visit v JOIN doctor d ON d.doctor_id = v.doctor_id GROUP BY d.speciality", "hard", "the same patient seen by two cardiologists counts once"),
    ("library", "For members with at least one unreturned loan, show the member's name and how many loans they have not returned.",
     "SELECT m.name, COUNT(*) FROM loan l JOIN member m ON m.member_id = l.member_id WHERE l.return_date IS NULL GROUP BY m.member_id, m.name", "medium", None),
    ("library", "For books borrowed by more than one different member, list each such book's title with the name of every member who borrowed it (one row per title-member pair).",
     "SELECT DISTINCT b.title, m.name FROM loan l JOIN book b ON b.book_id = l.book_id JOIN member m ON m.member_id = l.member_id WHERE l.book_id IN (SELECT book_id FROM loan GROUP BY book_id HAVING COUNT(DISTINCT member_id) > 1)", "hard", "first find the books (GROUP BY + HAVING), then join back for the pairs"),
    ("league", "Show the name of each player who appears in the score table for at least 3 matches, and how many matches that is.",
     "SELECT p.name, COUNT(*) FROM score s JOIN player p ON p.player_id = s.player_id GROUP BY p.player_id, p.name HAVING COUNT(*) >= 3", "medium", None),
])
