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
