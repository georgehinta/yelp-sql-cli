import os
import pymssql

# Function to connect to the database
def connect_to_database():
    try:
        # Credentials removed for the public copy; set them as environment variables
        conn = pymssql.connect(
            host=os.environ['YELP_DB_HOST'],
            user=os.environ['YELP_DB_USER'],
            password=os.environ['YELP_DB_PASSWORD'],
            database=os.environ['YELP_DB_NAME']
        )
        print("Connection successful!")
        return conn
    except Exception as e:
        print(f"Connection failed: {e}")
        return None

# Function to handle user login
def login():
    conn = connect_to_database()
    if not conn:
        print("Unable to connect to the database.")
        return None

    cursor = conn.cursor(as_dict=True)

    while True:
        user_id = input("Enter your User ID (or 'q' to quit): ").strip()
        if user_id.lower() == 'q':
            print("Exiting login.")
            conn.close()
            return None

        # Validate user_id
        try:
            query = "SELECT * FROM dbo.User_yelp WHERE user_id = %s"
            print(f"Executing query: {query}")
            cursor.execute(query, (user_id,))
            user = cursor.fetchone()
            if user:
                print(f"Welcome, {user['name']}!")
                conn.close()
                return user_id
            else:
                print("Invalid User ID. Please try again.")
        except Exception as e:
            print(f"Error during login: {e}")

# Function to search for businesses
def search_business():
    conn = connect_to_database()
    if not conn:
        print("Unable to connect to the database.")
        return

    cursor = conn.cursor(as_dict=True)

    try:
        # Prompt user for search criteria
        min_stars = float(input("Enter minimum number of stars (e.g., 4.0): "))
        city = input("Enter city (leave blank to ignore): ").strip()
        name = input("Enter business name or part of it (leave blank to ignore): ").strip()

        # Prompt user for sorting preference
        print("\nChoose sorting order:")
        print("1. By Name")
        print("2. By City")
        print("3. By Number of Stars")
        sort_choice = input("Enter choice (1/2/3): ").strip()

        # Determine sorting column
        if sort_choice == "1":
            order_by = "name"
        elif sort_choice == "2":
            order_by = "city"
        elif sort_choice == "3":
            order_by = "stars DESC"
        else:
            print("Invalid choice. Defaulting to sorting by Name.")
            order_by = "name"

        # Construct SQL query with filters
        query = f"""
        SELECT business_id, name, address, city, stars 
        FROM dbo.Business 
        WHERE stars >= %s
        """
        params = [min_stars]

        if city:
            query += " AND city LIKE %s"
            params.append(f"%{city}%")

        if name:
            query += " AND name LIKE %s"
            params.append(f"%{name}%")

        query += f" ORDER BY {order_by}"

        # Execute query
        cursor.execute(query, tuple(params))
        results = cursor.fetchall()

        # Display results
        if results:
            print("\nSearch Results:")
            for row in results:
                print(f"ID: {row['business_id']}, Name: {row['name']}, Address: {row['address']}, "
                      f"City: {row['city']}, Stars: {row['stars']}")
        else:
            print("\nNo businesses found matching the criteria.")

    except Exception as e:
        print(f"An error occurred: {e}")

    finally:
        conn.close()

# Function to search for users
def search_users():
    conn = connect_to_database()
    if not conn:
        print("Unable to connect to the database.")
        return

    cursor = conn.cursor(as_dict=True)

    try:
        # Prompt user for search criteria
        name = input("Enter user name or part of it (leave blank to ignore): ").strip()
        min_reviews = input("Enter minimum review count (leave blank to ignore): ").strip()
        min_stars = input("Enter minimum average stars (leave blank to ignore): ").strip()

        # Construct SQL query
        query = """
        SELECT user_id, name, review_count, useful, funny, cool, average_stars, yelping_since
        FROM dbo.User_yelp
        WHERE 1=1
        """
        params = []

        if name:
            query += " AND name LIKE %s"
            params.append(f"%{name}%")

        if min_reviews:
            query += " AND review_count >= %s"
            params.append(int(min_reviews))

        if min_stars:
            query += " AND average_stars >= %s"
            params.append(float(min_stars))

        query += " ORDER BY name"

        # Execute query
        cursor.execute(query, tuple(params))
        results = cursor.fetchall()

        # Display results
        if results:
            print("\nSearch Results:")
            for row in results:
                print(f"ID: {row['user_id']}, Name: {row['name']}, Review Count: {row['review_count']}, "
                      f"Useful: {row['useful']}, Funny: {row['funny']}, Cool: {row['cool']}, "
                      f"Avg Stars: {row['average_stars']}, Yelping Since: {row['yelping_since']}")
        else:
            print("\nNo users found matching the criteria.")

    except Exception as e:
        print(f"An error occurred: {e}")

    finally:
        conn.close()

# Function to make a friend
def make_friend(logged_in_user):
    conn = connect_to_database()
    if not conn:
        print("Unable to connect to the database.")
        return

    cursor = conn.cursor(as_dict=True)

    try:
        # Prompt for the friend's user ID
        friend_id = input("Enter the User ID of the user you want to add as a friend: ").strip()

        # Validate the friend's user ID
        query = "SELECT * FROM dbo.User_yelp WHERE user_id = %s"
        cursor.execute(query, (friend_id,))
        friend = cursor.fetchone()

        if not friend:
            print("User ID not found. Cannot add as a friend.")
            return

        # Check if the friendship already exists
        query = "SELECT * FROM dbo.Friendship WHERE user_id = %s AND friend = %s"
        cursor.execute(query, (logged_in_user, friend_id))
        existing_friendship = cursor.fetchone()

        if existing_friendship:
            print("You are already friends with this user.")
            return

        # Insert the friendship into the Friendship table
        query = "INSERT INTO dbo.Friendship (user_id, friend) VALUES (%s, %s)"
        cursor.execute(query, (logged_in_user, friend_id))
        conn.commit()  # Commit the transaction

        print(f"You are now friends with {friend['name']}!")

    except Exception as e:
        print(f"An error occurred: {e}")

    finally:
        conn.close()

# Function to check friendships
def check_friendships(logged_in_user):
    conn = connect_to_database()
    if not conn:
        print("Unable to connect to the database.")
        return

    cursor = conn.cursor(as_dict=True)

    try:
        # Query to get friendships
        query = "SELECT friend FROM dbo.Friendship WHERE user_id = %s"
        cursor.execute(query, (logged_in_user,))
        friendships = cursor.fetchall()

        if friendships:
            print("\nYour Friendships:")
            for friendship in friendships:
                # Get friend's name
                friend_id = friendship['friend']
                cursor.execute("SELECT name FROM dbo.User_yelp WHERE user_id = %s", (friend_id,))
                friend = cursor.fetchone()
                if friend:
                    print(f"Friend ID: {friend_id}, Name: {friend['name']}")
                else:
                    print(f"Friend ID: {friend_id}, Name: Unknown")
        else:
            print("You have no friends yet.")

    except Exception as e:
        print(f"An error occurred: {e}")

    finally:
        conn.close()

# Function to review a business
def review_business(logged_in_user):
    conn = connect_to_database()
    if not conn:
        print("Unable to connect to the database.")
        return

    cursor = conn.cursor(as_dict=True)

    try:
        # Step 1: User inputs the Business ID
        print("\nTo review a business, you need to provide the Business ID.")
        business_id = input("Enter the Business ID: ").strip()

        # Validate the Business ID
        cursor.execute("SELECT * FROM dbo.Business WHERE business_id = %s", (business_id,))
        business = cursor.fetchone()

        if not business:
            print("Invalid Business ID. No such business exists.")
            return

        # Step 2: Enter the number of stars (1 to 5)
        while True:
            try:
                stars = int(input("Enter the number of stars (integer between 1 and 5): "))
                if stars < 1 or stars > 5:
                    print("Stars must be an integer between 1 and 5. Please try again.")
                else:
                    break
            except ValueError:
                print("Invalid input. Please enter an integer between 1 and 5.")

        # Step 3: Automatically set 'useful', 'funny', and 'cool' values to 0
        useful = 0
        funny = 0
        cool = 0

        # Step 4: Create the review ID to fit within 22 characters
        from datetime import datetime
        current_date = datetime.now().strftime("%Y%m%d%H%M%S")  # Compact format: YYYYMMDDHHMMSS
        truncated_user_id = logged_in_user[-5:]  # Take the last 5 characters of the user_id
        review_id = f"{truncated_user_id}_{current_date}"  # Combine to form a unique ID

        # Ensure review_id is no longer than 22 characters
        review_id = review_id[:22]

        # Step 5: Insert the review into the Review table
        cursor.execute("""
            INSERT INTO dbo.Review (review_id, user_id, business_id, stars, useful, funny, cool, date)
            VALUES (%s, %s, %s, %s, %s, %s, %s, GETDATE())
        """, (review_id, logged_in_user, business_id, stars, useful, funny, cool))
        conn.commit()

        print(f"Review submitted successfully for business '{business['name']}'.")

        # Step 6: Verify triggers update Business table
        print("Updating business star ratings and review count using database triggers...")
        # Assuming the triggers are already set up, they will automatically update
        # the `stars` and `review_count` for the business in the Business table.

        # Optional verification: Fetch and display the updated business info
        cursor.execute("SELECT stars, review_count FROM dbo.Business WHERE business_id = %s", (business_id,))
        updated_business = cursor.fetchone()
        print(f"Updated Business Info: Stars = {updated_business['stars']}, Review Count = {updated_business['review_count']}")

    except Exception as e:
        print(f"An error occurred: {e}")

    finally:
        conn.close()

# Function to check reviews for a business
def check_business_reviews():
    conn = connect_to_database()
    if not conn:
        print("Unable to connect to the database.")
        return

    cursor = conn.cursor(as_dict=True)

    try:
        # Step 1: User inputs the Business ID
        print("\nTo check reviews, you need to provide the Business ID.")
        business_id = input("Enter the Business ID: ").strip()

        # Validate the Business ID
        cursor.execute("SELECT * FROM dbo.Business WHERE business_id = %s", (business_id,))
        business = cursor.fetchone()

        if not business:
            print("Invalid Business ID. No such business exists.")
            return

        # Step 2: Query the reviews for the business
        cursor.execute("""
            SELECT r.review_id, r.user_id, r.stars, r.useful, r.funny, r.cool, r.date
            FROM dbo.Review r
            WHERE r.business_id = %s
            ORDER BY r.date DESC
        """, (business_id,))
        reviews = cursor.fetchall()

        # Display the reviews
        print(f"\nReviews for '{business['name']}' ({business['address']}, {business['city']}):")
        if reviews:
            for review in reviews:
                print(f"\nReview ID: {review['review_id']}")
                print(f"Reviewer ID: {review['user_id']}")
                print(f"Stars: {review['stars']}")
                print(f"Useful: {review['useful']}, Funny: {review['funny']}, Cool: {review['cool']}")
                print(f"Date: {review['date']}")
            # Step 3: Calculate and display the total number of reviews
            total_reviews = len(reviews)
            print(f"\nTotal Number of Reviews: {total_reviews}")
        else:
            print("No reviews found for this business.")

    except Exception as e:
        print(f"An error occurred: {e}")

    finally:
        conn.close()

# Function to check reviews written by a user
def check_user_reviews():
    conn = connect_to_database()
    if not conn:
        print("Unable to connect to the database.")
        return

    cursor = conn.cursor(as_dict=True)

    try:
        # Step 1: User inputs the User ID
        print("\nTo check reviews, you need to provide the User ID.")
        user_id = input("Enter the User ID: ").strip()

        # Validate the User ID
        cursor.execute("SELECT * FROM dbo.User_yelp WHERE user_id = %s", (user_id,))
        user = cursor.fetchone()

        if not user:
            print("Invalid User ID. No such user exists.")
            return

        # Step 2: Query the reviews written by the user
        cursor.execute("""
            SELECT r.review_id, r.business_id, r.stars, r.useful, r.funny, r.cool, r.date
            FROM dbo.Review r
            WHERE r.user_id = %s
            ORDER BY r.date DESC
        """, (user_id,))
        reviews = cursor.fetchall()

        # Display the reviews
        print(f"\nReviews written by '{user['name']}' (User ID: {user_id}):")
        if reviews:
            for review in reviews:
                print(f"\nReview ID: {review['review_id']}")
                print(f"Business ID: {review['business_id']}")
                print(f"Stars: {review['stars']}")
                print(f"Useful: {review['useful']}, Funny: {review['funny']}, Cool: {review['cool']}")
                print(f"Date: {review['date']}")
            # Step 3: Calculate and display the total number of reviews
            total_reviews = len(reviews)
            print(f"\nTotal Number of Reviews: {total_reviews}")
        else:
            print("No reviews found for this user.")

    except Exception as e:
        print(f"An error occurred: {e}")

    finally:
        conn.close()

# Updated main menu to include the new functions
if __name__ == "__main__":
    print("Starting Yelp App...")
    logged_in_user = login()
    if logged_in_user:
        print(f"User {logged_in_user} is logged in!")

        while True:
            print("\nMain Menu:")
            print("1. Search Business")
            print("2. Search Users")
            print("3. Make Friend")
            print("4. Check Friendships")
            print("5. Review Business")
            print("6. Check Business Reviews")
            print("7. Check User Reviews")
            print("8. Exit")
            choice = input("Enter your choice: ").strip()

            if choice == "1":
                search_business()
            elif choice == "2":
                search_users()
            elif choice == "3":
                make_friend(logged_in_user)
            elif choice == "4":
                check_friendships(logged_in_user)
            elif choice == "5":
                review_business(logged_in_user)
            elif choice == "6":
                check_business_reviews()
            elif choice == "7":
                check_user_reviews()
            elif choice == "8":
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Please try again.")
    else:
        print("Login process failed.")
