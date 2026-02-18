import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# ---------------- DATABASE CONNECTION ---------------- #

def create_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Farooq@2401",   # change if needed
        database="ftms"
    )

# ---------------- MAIN APPLICATION ---------------- #

class FTMS:

    def __init__(self, root):
        self.root = root
        self.root.title("Film Ticket Management System")
        self.root.geometry("900x650")
        self.user_id = None
        self.user_role = None
        self.login_screen()

    # ---------------- COMMON ---------------- #

    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    # ---------------- LOGIN SCREEN ---------------- #

    def login_screen(self):
        self.clear_screen()

        tk.Label(self.root, text="🎬 FILM TICKET MANAGEMENT SYSTEM",
                 font=("Arial", 20, "bold"),
                 fg="darkblue").pack(pady=20)

        tk.Label(self.root, text="Login",
                 font=("Arial", 16, "bold")).pack(pady=10)

        tk.Label(self.root, text="Username").pack()
        self.username = tk.Entry(self.root, width=40)
        self.username.pack(pady=5)

        tk.Label(self.root, text="Password").pack()
        self.password = tk.Entry(self.root, show="*", width=40)
        self.password.pack(pady=5)

        tk.Button(self.root, text="Login",
                  width=20,
                  command=self.login).pack(pady=10)

        tk.Button(self.root, text="Register",
                  width=20,
                  command=self.register_screen).pack()

    # ---------------- REGISTER ---------------- #

    def register_screen(self):
        self.clear_screen()

        tk.Label(self.root, text="User Registration",
                 font=("Arial", 18, "bold")).pack(pady=20)

        tk.Label(self.root, text="Username").pack()
        self.reg_user = tk.Entry(self.root, width=40)
        self.reg_user.pack(pady=5)

        tk.Label(self.root, text="Password").pack()
        self.reg_pass = tk.Entry(self.root, show="*", width=40)
        self.reg_pass.pack(pady=5)

        tk.Label(self.root, text="Email").pack()
        self.reg_email = tk.Entry(self.root, width=40)
        self.reg_email.pack(pady=5)

        tk.Button(self.root, text="Register",
                  width=20,
                  command=self.register).pack(pady=10)

        tk.Button(self.root, text="Back",
                  width=20,
                  command=self.login_screen).pack()

    def register(self):
        conn = create_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO Users (Username, Password, Email)
                VALUES (%s, %s, %s)
            """, (self.reg_user.get(),
                  self.reg_pass.get(),
                  self.reg_email.get()))

            conn.commit()
            messagebox.showinfo("Success", "Registration Successful")
            self.login_screen()

        except:
            messagebox.showerror("Error", "Username already exists")

        conn.close()

    # ---------------- LOGIN FUNCTION ---------------- #

    def login(self):
        conn = create_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT UserID, Role
            FROM Users
            WHERE Username=%s AND Password=%s
        """, (self.username.get(),
              self.password.get()))

        user = cursor.fetchone()
        conn.close()

        if user:
            self.user_id, self.user_role = user
            if self.user_role.lower() == "admin":
                self.admin_dashboard()
            else:
                self.user_dashboard()
        else:
            messagebox.showerror("Error", "Invalid Username or Password")

    # ---------------- ADMIN DASHBOARD ---------------- #

    def admin_dashboard(self):
        self.clear_screen()

        tk.Label(self.root,
                 text="🎬 ADMIN CONTROL PANEL",
                 font=("Arial", 20, "bold"),
                 fg="darkblue").pack(pady=20)

        tk.Label(self.root,
                 text="Manage Movies, Shows and System Analytics",
                 font=("Arial", 12)).pack(pady=5)

        tk.Button(self.root, text="📊 Analytics Dashboard",
                  width=30,
                  command=self.admin_analytics).pack(pady=8)

        tk.Button(self.root, text="🎥 Add Movie",
                  width=30,
                  command=self.add_movie_screen).pack(pady=8)

        tk.Button(self.root, text="🎞 Add Show",
                  width=30,
                  command=self.add_show_screen).pack(pady=8)

        tk.Button(self.root, text="💰 View Total Revenue",
                  width=30,
                  command=self.view_revenue).pack(pady=8)

        tk.Button(self.root, text="🚪 Logout",
                  width=30,
                  command=self.login_screen).pack(pady=20)

        tk.Button(self.root, text="📊 Show Booking Graph",
          width=30,
          command=self.show_booking_graph).pack(pady=10)

    # ---------------- ADMIN ANALYTICS ---------------- #

    def admin_analytics(self):
        self.clear_screen()

        tk.Label(self.root,
                 text="📊 ADMIN ANALYTICS DASHBOARD",
                 font=("Arial", 18, "bold")).pack(pady=20)

        conn = create_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT IFNULL(SUM(TotalAmount),0) FROM Bookings")
        revenue = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM Users")
        total_users = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM Bookings")
        total_bookings = cursor.fetchone()[0]

        cursor.execute("""SELECT ShowID, COUNT(*) FROM Bookings GROUP BY ShowID""")

        results = cursor.fetchall()

        for row in results:
            show_id = row[0]
            show_bookings = row[1]

            print(f"Show ID: {show_id}, Total Bookings: {show_bookings}")


        cursor.execute("""
            SELECT M.Title, COUNT(B.BookingID) AS total
            FROM Bookings B
            JOIN Shows S ON B.ShowID = S.ShowID
            JOIN Movies M ON S.MovieID = M.MovieID
            GROUP BY M.Title
            ORDER BY total DESC
            LIMIT 1
        """)
        top_movie = cursor.fetchone()

        conn.close()

        tk.Label(self.root, text=f"💰 Total Revenue: ₹ {revenue}",
                 font=("Arial", 12)).pack(pady=5)

        tk.Label(self.root, text=f"👤 Total Users: {total_users}",
                 font=("Arial", 12)).pack(pady=5)

        tk.Label(self.root, text=f"🎟 Total Bookings: {total_bookings}",
                 font=("Arial", 12)).pack(pady=5)

        if top_movie:
            tk.Label(self.root,
                     text=f"🔥 Most Booked Movie: {top_movie[0]} ({top_movie[1]} bookings)",
                     font=("Arial", 12)).pack(pady=5)

        tk.Button(self.root, text="Back",
                  command=self.admin_dashboard).pack(pady=20)

        # --- code for Pandas ---- #
    def show_booking_graph(self):
        self.clear_screen()

        tk.Label(self.root,
                 text="📊 Show-wise Booking Analysis",
                 font=("Arial", 18, "bold")).pack(pady=20)

        conn = create_connection()

        query = """
            SELECT S.ShowID, M.Title, SUM(B.SeatsBooked) AS TotalSeats
            FROM Bookings B
            JOIN Shows S ON B.ShowID = S.ShowID
            JOIN Movies M ON S.MovieID = M.MovieID
            GROUP BY S.ShowID, M.Title
        """

        df = pd.read_sql(query, conn)
        conn.close()

        if df.empty:
            tk.Label(self.root, text="No booking data available").pack()
            tk.Button(self.root, text="Back",
                      command=self.admin_dashboard).pack(pady=20)
            return

        fig, ax = plt.subplots(figsize=(7, 4))

        labels = df["Title"] + " (ID:" + df["ShowID"].astype(str) + ")"

        ax.bar(labels, df["TotalSeats"])
        ax.set_title("Total Seats Booked Per Show")
        ax.set_xlabel("Show")
        ax.set_ylabel("Seats Booked")

        plt.xticks(rotation=45)

        canvas = FigureCanvasTkAgg(fig, master=self.root)
        canvas.draw()
        canvas.get_tk_widget().pack(pady=20)

        tk.Button(self.root, text="Back",
                  command=self.admin_dashboard).pack(pady=20)

    # ---------------- VIEW REVENUE ---------------- #

    def view_revenue(self):
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT IFNULL(SUM(TotalAmount),0) FROM Bookings")
        total = cursor.fetchone()[0]
        conn.close()
        messagebox.showinfo("Total Revenue", f"₹ {total}")

    # ---------------- ADD MOVIE ---------------- #

    def add_movie_screen(self):
        self.clear_screen()

        tk.Label(self.root, text="🎥 Add New Movie",
                 font=("Arial", 18, "bold")).pack(pady=20)

        labels = ["Title", "Genre", "Language",
                  "Duration (minutes)", "Rating (1-10)"]

        self.movie_entries = []

        for label in labels:
            tk.Label(self.root, text=label).pack()
            entry = tk.Entry(self.root, width=40)
            entry.pack(pady=5)
            self.movie_entries.append(entry)

        tk.Button(self.root, text="Save Movie",
                  command=self.add_movie).pack(pady=10)

        tk.Button(self.root, text="Back",
                  command=self.admin_dashboard).pack()

    def add_movie(self):
        conn = create_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO Movies (Title, Genre, Language, Duration, Rating)
            VALUES (%s,%s,%s,%s,%s)
        """, tuple(e.get() for e in self.movie_entries))

        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Movie Added Successfully")
        self.admin_dashboard()

    # ---------------- ADD SHOW ---------------- #

    def add_show_screen(self):
        self.clear_screen()

        tk.Label(self.root, text="🎞 Add New Show",
                 font=("Arial", 18, "bold")).pack(pady=20)

        labels = ["Movie ID",
                  "Showtime (YYYY-MM-DD HH:MM:SS)",
                  "Hall Number",
                  "Ticket Price",
                  "Available Seats"]

        self.show_entries = []

        for label in labels:
            tk.Label(self.root, text=label).pack()
            entry = tk.Entry(self.root, width=40)
            entry.pack(pady=5)
            self.show_entries.append(entry)

        tk.Button(self.root, text="Add Show",
                  command=self.add_show).pack(pady=10)

        tk.Button(self.root, text="Back",
                  command=self.admin_dashboard).pack()

    def add_show(self):
        conn = create_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO Shows (MovieID, Showtime, HallNumber, Price, AvailableSeats)
            VALUES (%s,%s,%s,%s,%s)
        """, tuple(e.get() for e in self.show_entries))

        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Show Added Successfully")
        self.admin_dashboard()

    # ---------------- USER DASHBOARD ---------------- #

    def user_dashboard(self):
        self.clear_screen()

        tk.Label(self.root, text="🎟 BOOK TICKETS",
                 font=("Arial", 20, "bold")).pack(pady=20)

        self.show_combo = ttk.Combobox(self.root, width=60)
        self.load_shows()
        self.show_combo.pack(pady=10)

        tk.Label(self.root, text="Number of Seats").pack()
        self.seat_entry = tk.Entry(self.root)
        self.seat_entry.pack(pady=5)

        tk.Button(self.root, text="Book Ticket",
                  command=self.book_ticket).pack(pady=10)

        tk.Button(self.root, text="View My Bookings",
                  command=self.view_bookings).pack(pady=5)

        tk.Button(self.root, text="Logout",
                  command=self.login_screen).pack(pady=20)

    def load_shows(self):
        conn = create_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT S.ShowID, M.Title, S.Showtime, S.AvailableSeats
            FROM Shows S
            JOIN Movies M ON S.MovieID = M.MovieID
        """)

        shows = cursor.fetchall()
        conn.close()

        self.show_dict = {
            f"{s[1]} - {s[2]} | Available Seats: {s[3]} (ID:{s[0]})": s[0]
            for s in shows
        }

        self.show_combo["values"] = list(self.show_dict.keys())


    def book_ticket(self):
        show_id = self.show_dict.get(self.show_combo.get())

        if not show_id:
            messagebox.showerror("Error", "Select a show")
            return

        seats = int(self.seat_entry.get())

        conn = create_connection()
        conn.start_transaction()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT AvailableSeats, Price
            FROM Shows
            WHERE ShowID=%s FOR UPDATE
        """, (show_id,))

        available, price = cursor.fetchone()

        if available < seats:
            messagebox.showerror("Error", "Not enough seats available")
            conn.rollback()
        else:
            total = seats * price

            cursor.execute("""
                UPDATE Shows
                SET AvailableSeats = AvailableSeats - %s
                WHERE ShowID=%s
            """, (seats, show_id))

            cursor.execute("""
                INSERT INTO Bookings(UserID, ShowID, SeatsBooked, TotalAmount)
                VALUES (%s,%s,%s,%s)
            """, (self.user_id, show_id, seats, total))

            conn.commit()
            messagebox.showinfo("Success",
                                f"Booking Confirmed!\nTotal Amount: ₹{total}")

        conn.close()

    def view_bookings(self):
        self.clear_screen()

        tk.Label(self.root, text="📄 MY BOOKINGS",
                 font=("Arial", 18, "bold")).pack(pady=20)

        tree = ttk.Treeview(self.root,
                            columns=("ShowID", "Seats", "Total"),
                            show="headings")

        tree.heading("ShowID", text="Show ID")
        tree.heading("Seats", text="Seats Booked")
        tree.heading("Total", text="Total Amount")

        tree.pack(fill="both", expand=True)

        conn = create_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT ShowID, SeatsBooked, TotalAmount
            FROM Bookings
            WHERE UserID=%s
        """, (self.user_id,))

        for row in cursor.fetchall():
            tree.insert("", tk.END, values=row)

        conn.close()

        tk.Button(self.root, text="Back",
                  command=self.user_dashboard).pack(pady=20)


# ---------------- RUN PROGRAM ---------------- #

root = tk.Tk()
app = FTMS(root)
root.mainloop()
