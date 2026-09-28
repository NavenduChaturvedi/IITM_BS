CREATE TABLE doctor (doctor_id INTEGER PRIMARY KEY, name TEXT NOT NULL, speciality TEXT, fee INTEGER);
CREATE TABLE patient (patient_id INTEGER PRIMARY KEY, name TEXT NOT NULL, city TEXT, birth_year INTEGER);
CREATE TABLE visit (visit_id INTEGER PRIMARY KEY, doctor_id INTEGER REFERENCES doctor(doctor_id),
                    patient_id INTEGER REFERENCES patient(patient_id), visit_date TEXT, paid INTEGER);
INSERT INTO doctor VALUES (1,'Dr Rao','cardiology',800),(2,'Dr Sen','dermatology',600),(3,'Dr Iyer','cardiology',900),(4,'Dr Khan','paediatrics',NULL);
INSERT INTO patient VALUES (1,'Anu','Chennai',1990),(2,'Babu','Madurai',1985),(3,'Chaya','Chennai',2001),(4,'Dinesh',NULL,1978),(5,'Elan','Salem',2010);
INSERT INTO visit VALUES (1,1,1,'2026-04-01',800),(2,2,1,'2026-04-02',600),(3,1,2,'2026-04-02',800),(4,3,3,'2026-04-03',NULL),
 (5,2,4,'2026-04-05',600),(6,1,1,'2026-04-07',800),(7,3,2,'2026-04-08',900);
