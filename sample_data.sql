-- Made-up sample data so the app can be tried without the real Yelp dataset.
-- None of these businesses, people or reviews are real.
-- IDs are 22 characters, like Yelp's.

INSERT INTO Business (business_id, name, address, city, postal_code, stars, review_count) VALUES
('bizBlueHeronCafe000001', 'Blue Heron Cafe',        '120 Harbour Rd',    'Vancouver', 'V6B 1A1', 4.5, 0),
('bizMapleNoodleBar00002', 'Maple Noodle Bar',       '88 Kingsway',       'Vancouver', 'V5T 2B2', 4.0, 0),
('bizGranvilleTacos00003', 'Granville Street Tacos', '901 Granville St',  'Vancouver', 'V6Z 1L3', 3.5, 0),
('bizNorthShoreBakery004', 'North Shore Bakery',     '15 Lonsdale Ave',   'North Vancouver', 'V7M 2E4', 5.0, 0),
('bizBurnabyBikeShop0005', 'Burnaby Bike Shop',      '4400 Hastings St',  'Burnaby',   'V5C 2K1', 4.5, 0),
('bizMetrotownSushi00006', 'Metrotown Sushi',        '4700 Kingsway',     'Burnaby',   'V5H 4M1', 3.0, 0),
('bizCoquitlamPho0000007', 'Coquitlam Pho House',    '2929 Barnet Hwy',   'Coquitlam', 'V3B 5R5', 4.0, 0),
('bizRiverviewDiner00008', 'Riverview Diner',        '1200 Pinetree Way', 'Coquitlam', 'V3B 7Y3', 2.5, 0),
('bizQueenStPizza0000009', 'Queen Street Pizza',     '300 Queen St W',    'Toronto',   'M5V 2A2', 4.0, 0),
('bizLakeshoreCoffee0010', 'Lakeshore Coffee',       '55 Lakeshore Blvd', 'Toronto',   'M5E 1A4', 3.5, 0),
('bizKensingtonBooks0011', 'Kensington Books',       '210 Augusta Ave',   'Toronto',   'M5T 2L6', 5.0, 0),
('bizMountainViewGym0012', 'Mountain View Gym',      '77 Seymour St',     'Vancouver', 'V6B 3K9', 3.5, 0);

INSERT INTO User_yelp (user_id, name, review_count, yelping_since, useful, funny, cool, fans, average_stars) VALUES
('usrAvaDemo000000000001', 'Ava',   0, '2018-03-14 10:00:00', 12, 3, 5, 2, 4.00),
('usrBenDemo000000000002', 'Ben',   0, '2019-07-01 09:30:00',  4, 1, 0, 0, 3.50),
('usrChloeDemo0000000003', 'Chloe', 0, '2016-11-20 18:45:00', 40, 9, 22, 7, 4.20),
('usrDevDemo000000000004', 'Dev',   0, '2021-01-05 12:00:00',  1, 0, 1, 0, 3.00),
('usrEmmaDemo00000000005', 'Emma',  0, '2017-05-09 08:15:00', 18, 6, 10, 3, 4.50),
('usrFinnDemo00000000006', 'Finn',  0, '2020-09-30 21:10:00',  0, 0, 0, 0, 2.50),
('usrGraceDemo0000000007', 'Grace', 0, '2015-02-11 14:00:00', 55, 14, 31, 12, 4.10),
('usrHugoDemo00000000008', 'Hugo',  0, '2022-06-18 16:20:00',  2, 2, 1, 0, 3.80);

-- Reviews go in after the users and businesses, so the trigger fills in the counts and stars.
INSERT INTO Review (review_id, user_id, business_id, stars, useful, funny, cool, date) VALUES
('revAva01_0000000000001', 'usrAvaDemo000000000001', 'bizBlueHeronCafe000001', 5, 3, 0, 2, '2024-01-10 09:12:00'),
('revAva02_0000000000002', 'usrAvaDemo000000000001', 'bizMapleNoodleBar00002', 4, 1, 0, 0, '2024-02-03 19:40:00'),
('revAva03_0000000000003', 'usrAvaDemo000000000001', 'bizNorthShoreBakery004', 5, 2, 1, 1, '2024-03-21 08:05:00'),
('revBen01_0000000000004', 'usrBenDemo000000000002', 'bizGranvilleTacos00003', 3, 0, 1, 0, '2024-01-28 13:30:00'),
('revBen02_0000000000005', 'usrBenDemo000000000002', 'bizMetrotownSushi00006', 3, 0, 0, 0, '2024-04-02 18:00:00'),
('revChl01_0000000000006', 'usrChloeDemo0000000003', 'bizBlueHeronCafe000001', 4, 5, 0, 3, '2023-12-01 10:00:00'),
('revChl02_0000000000007', 'usrChloeDemo0000000003', 'bizBurnabyBikeShop0005', 5, 4, 0, 2, '2024-02-14 15:15:00'),
('revChl03_0000000000008', 'usrChloeDemo0000000003', 'bizCoquitlamPho0000007', 4, 2, 0, 1, '2024-05-05 12:45:00'),
('revDev01_0000000000009', 'usrDevDemo000000000004', 'bizRiverviewDiner00008', 2, 1, 2, 0, '2024-03-09 07:50:00'),
('revEmm01_0000000000010', 'usrEmmaDemo00000000005', 'bizQueenStPizza0000009', 4, 1, 0, 1, '2024-01-19 20:20:00'),
('revEmm02_0000000000011', 'usrEmmaDemo00000000005', 'bizKensingtonBooks0011', 5, 3, 0, 2, '2024-02-22 11:11:00'),
('revEmm03_0000000000012', 'usrEmmaDemo00000000005', 'bizLakeshoreCoffee0010', 4, 0, 0, 0, '2024-06-01 08:30:00'),
('revFin01_0000000000013', 'usrFinnDemo00000000006', 'bizRiverviewDiner00008', 3, 0, 0, 0, '2024-04-17 17:05:00'),
('revFin02_0000000000014', 'usrFinnDemo00000000006', 'bizMountainViewGym0012', 2, 0, 1, 0, '2024-05-29 06:40:00'),
('revGra01_0000000000015', 'usrGraceDemo0000000007', 'bizNorthShoreBakery004', 5, 6, 1, 4, '2023-11-11 09:00:00'),
('revGra02_0000000000016', 'usrGraceDemo0000000007', 'bizMapleNoodleBar00002', 4, 2, 0, 1, '2024-03-03 19:00:00'),
('revGra03_0000000000017', 'usrGraceDemo0000000007', 'bizMountainViewGym0012', 4, 1, 0, 0, '2024-06-12 07:15:00'),
('revHug01_0000000000018', 'usrHugoDemo00000000008', 'bizMetrotownSushi00006', 3, 0, 0, 0, '2024-02-08 18:30:00'),
('revHug02_0000000000019', 'usrHugoDemo00000000008', 'bizCoquitlamPho0000007', 4, 1, 0, 0, '2024-04-25 13:10:00'),
('revHug03_0000000000020', 'usrHugoDemo00000000008', 'bizLakeshoreCoffee0010', 3, 0, 0, 0, '2024-05-18 10:10:00');

INSERT INTO Friendship (user_id, friend) VALUES
('usrAvaDemo000000000001', 'usrChloeDemo0000000003'),
('usrAvaDemo000000000001', 'usrEmmaDemo00000000005'),
('usrChloeDemo0000000003', 'usrAvaDemo000000000001'),
('usrGraceDemo0000000007', 'usrHugoDemo00000000008');
