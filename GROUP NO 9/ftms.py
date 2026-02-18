import mysql.connector

def create_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Farooq@2401",
        database="ftms"
    )

def book_ticket(user_id, show_id, num_seats):
    conn = create_connection()
    if conn is None:
        return

    try:
        conn.start_transaction()
        cursor = conn.cursor()

        # 1️⃣ Check available seats and get price
        cursor.execute(
            "SELECT AvailableSeats,price FROM Shows WHERE ShowID = %s FOR UPDATE",
            (show_id,)
        )
        result = cursor.fetchone()

        if result is None:
            print("Show not found!")
            conn.rollback()
            return

        available_seats, price = result

        if available_seats < num_seats:
            print("Not enough seats available!")
            conn.rollback()
            return

        # 2️⃣ Calculate total amount
        total_amount = price * num_seats

        # 3️⃣ Update available seats
        cursor.execute(
            "UPDATE Shows SET AvailableSeats = AvailableSeats - %s WHERE ShowID = %s",
            (num_seats, show_id)
        )

        # 4️⃣ Insert booking record
        cursor.execute(
            """
            INSERT INTO Bookings (UserID, ShowID, SeatsBooked, TotalAmount)
            VALUES (%s, %s, %s, %s)
            """,
            (user_id, show_id, num_seats, total_amount)
        )

        # 5️⃣ Commit transaction
        conn.commit()
        print(f"Booking Successful! Total Amount: ₹{total_amount}")

    except mysql.connector.Error as err:
        conn.rollback()
        print("Database Error:", err)

    finally:
        cursor.close()
        conn.close()

if __name__ == "__main__":
    user_id = int(input("Enter User ID: "))
    show_id = int(input("Enter Show ID: "))
    num_seats = int(input("Enter Number of Seats: "))

    book_ticket(user_id, show_id, num_seats)

