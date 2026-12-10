# Yelp SQL CLI

A command-line Yelp client in Python. You log in as a Yelp user, then search businesses and users, add friends, write reviews and read them. Every action is a SQL query against a Business / User / Review / Friendship database.

Solo assignment for CMPT 354 (Database Systems I) at SFU, Fall 2024.

```text
Enter your User ID (or 'q' to quit): usrAvaDemo000000000001
Welcome, Ava!

Main Menu:
1. Search Business      5. Review Business
2. Search Users         6. Check Business Reviews
3. Make Friend          7. Check User Reviews
4. Check Friendships    8. Exit
Enter your choice: 1
Enter minimum number of stars (e.g., 4.0): 4
Enter city (leave blank to ignore): vancouver
Enter business name or part of it (leave blank to ignore):
Enter choice (1/2/3): 3

Search Results:
ID: bizNorthShoreBakery004, Name: North Shore Bakery, Address: 15 Lonsdale Ave, City: North Vancouver, Stars: 5
ID: bizBlueHeronCafe000001, Name: Blue Heron Cafe, Address: 120 Harbour Rd, City: Vancouver, Stars: 4.5
ID: bizMapleNoodleBar00002, Name: Maple Noodle Bar, Address: 88 Kingsway, City: Vancouver, Stars: 4

Enter your choice: 5
Enter the Business ID: bizRiverviewDiner00008
Enter the number of stars (integer between 1 and 5): 5
Review submitted successfully for business 'Riverview Diner'.
Updated Business Info: Stars = 3.5, Review Count = 3
```

(Menu shown in two columns here to save space.)

## Run it

Python 3.8 or newer. Nothing to install for the default mode.

```bash
git clone https://github.com/georgehinta/yelp-sql-cli
cd yelp-sql-cli
python setup_db.py      # builds yelp.db with made-up sample data
python yelp_app.py      # log in with usrAvaDemo000000000001
python test_app.py      # 8 end-to-end tests
```

Other sample users: `usrChloeDemo0000000003`, `usrGraceDemo0000000007`, `usrHugoDemo00000000008`. `python setup_db.py --reset` puts the database back to the start.

## How it works

- **Login** checks the user ID against `User_yelp` and keeps it for the session.
- **Search Business** filters on minimum stars, city and name (partial matches with `LIKE`) and sorts by name, city or stars.
- **Search Users** filters on name, minimum review count and minimum average stars.
- **Make Friend** checks that the other user exists and that the friendship isn't already there before inserting it.
- **Review Business** validates the business ID and the 1 to 5 star rating, builds a review ID that fits the 22-character column, and inserts the review. A trigger on `Review` then recalculates the business's review count and star rating (rounded to the nearest half star), and the app reads them back.
- **Check Business / User Reviews** list the reviews, newest first, with a total.

Every user input goes into the SQL as a parameter (`%s`), never pasted into the query string. The one part that can't be a parameter, the `ORDER BY` column, is picked from a fixed list based on the menu choice. So input like `' OR 1=1 --` is just treated as a name to search for (there's a test for that).

## The database

The course version ran on SFU's SQL Server with the full Yelp dataset, which is no longer available to me. So that someone can try it, this copy adds:

- `schema.sql`: the four tables, with keys, foreign keys, checks and the review trigger, written for SQLite.
- `sample_data.sql`: 12 businesses, 8 users, 20 reviews and 4 friendships. All made up.
- `db.py`: a small connection layer. If `YELP_DB_HOST` is set it connects to SQL Server with `pymssql` like the original. Otherwise it opens the local `yelp.db` and translates the few SQL Server bits the app uses (`dbo.` prefixes, `%s` placeholders, `GETDATE()`).

To run it against SQL Server instead, load your own data, then `pip install -r requirements.txt` and set `YELP_DB_HOST`, `YELP_DB_USER`, `YELP_DB_PASSWORD` and `YELP_DB_NAME`.

The real dataset is the [Yelp Open Dataset](https://www.yelp.com/dataset). It is not included here.

## Notes

- The first commit is the app as I submitted it, except that the server name, login and password were taken out and read from environment variables. The second commit swaps the direct `pymssql.connect` for `db.connect()`. The rest of `yelp_app.py` is unchanged.
- Tech: Python, SQL (SQL Server for the course, SQLite here), `pymssql`, `unittest`.
