-- Schema for the Yelp app, written for SQLite (python setup_db.py builds yelp.db from it).
-- The course version ran on SQL Server with the same tables in the dbo schema.
-- Only the columns the app reads or writes are included.

CREATE TABLE Business (
    business_id   CHAR(22)      PRIMARY KEY,
    name          VARCHAR(60)   NOT NULL,
    address       VARCHAR(75),
    city          VARCHAR(30)   NOT NULL,
    postal_code   VARCHAR(7),
    stars         DECIMAL(2,1)  CHECK (stars BETWEEN 1 AND 5),
    review_count  INTEGER       NOT NULL DEFAULT 0 CHECK (review_count >= 0)
);

CREATE TABLE User_yelp (
    user_id        CHAR(22)      PRIMARY KEY,
    name           VARCHAR(35)   NOT NULL,
    review_count   INTEGER       NOT NULL DEFAULT 0 CHECK (review_count >= 0),
    yelping_since  DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    useful         INTEGER       NOT NULL DEFAULT 0,
    funny          INTEGER       NOT NULL DEFAULT 0,
    cool           INTEGER       NOT NULL DEFAULT 0,
    fans           INTEGER       NOT NULL DEFAULT 0,
    average_stars  DECIMAL(3,2)  CHECK (average_stars BETWEEN 1 AND 5)
);

CREATE TABLE Review (
    review_id    CHAR(22)  PRIMARY KEY,
    user_id      CHAR(22)  NOT NULL REFERENCES User_yelp(user_id),
    business_id  CHAR(22)  NOT NULL REFERENCES Business(business_id),
    stars        INTEGER   NOT NULL CHECK (stars BETWEEN 1 AND 5),
    useful       INTEGER   NOT NULL DEFAULT 0,
    funny        INTEGER   NOT NULL DEFAULT 0,
    cool         INTEGER   NOT NULL DEFAULT 0,
    date         DATETIME  NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE Friendship (
    user_id  CHAR(22)  NOT NULL REFERENCES User_yelp(user_id),
    friend   CHAR(22)  NOT NULL REFERENCES User_yelp(user_id),
    PRIMARY KEY (user_id, friend),
    CHECK (user_id <> friend)
);

-- A new review updates the business's review count and star rating
-- (rounded to the nearest half star, like Yelp) and the reviewer's stats.
-- review_business() in yelp_app.py relies on this.
CREATE TRIGGER review_added AFTER INSERT ON Review
BEGIN
    UPDATE Business
       SET review_count = (SELECT COUNT(*) FROM Review WHERE business_id = NEW.business_id),
           stars = (SELECT ROUND(AVG(stars) * 2) / 2.0 FROM Review WHERE business_id = NEW.business_id)
     WHERE business_id = NEW.business_id;
    UPDATE User_yelp
       SET review_count = (SELECT COUNT(*) FROM Review WHERE user_id = NEW.user_id),
           average_stars = (SELECT ROUND(AVG(stars), 2) FROM Review WHERE user_id = NEW.user_id)
     WHERE user_id = NEW.user_id;
END;
