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
