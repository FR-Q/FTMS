import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector

# ---------------- DATABASE ---------------- #

def create_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Farooq@2401",
        database="ftms"
    )

# ---------------- MAIN APP ---------------- #

class FTMS:
    def __init__(self, root):
        self.root = root
        self.root.title("Film Ticket Management System")
        self.root.geometry("700x500")
        self.user_id = None
        self.user_role = None
        self.login_screen()

    # ---------------- LOGIN SCREEN ---------------- #

    def login_screen(self):
        self.clear_screen()

        tk.Label(self.root, text="🎬 FTMS Login", font=("Arial", 20, "bold")).pack(pady=20)

        tk.Label(self.root, text="Username").pack()
        self.username = tk.Entry(self.root)
        self.username.pack()

        tk.Label(self.root, text="Password").pack()
        self.password = tk.Entry(self.root, show="*")
        self.password.pack()

        tk.Button(self.root, text="Login", command=self.login).pack(pady=15)

    def login(self):
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT UserID, Role FROM Users WHERE Username=%s AND Password=%s",
                       (self.username.get(), self.password.get()))
        user = cursor.fetchone()
        conn.close()

        if user:
            self.user_id, self.user_role = user
            if self.user_role.lower() == "admin":
                self.admin_dashboard()
            else:
                self.user_dashboard()
        else:
            messagebox.showerror("Error", "Invalid credentials!")

    # ---------------- USER DASHBOARD ---------------- #

    def user_dashboard(self):
        self.clear_screen()

        tk.Label(self.root, text="🎟 Book Ticket", font=("Arial", 18)).pack(pady=10)

        self.show_combo = ttk.Combobox(self.root, width=40)
        self.load_shows()
        self.show_combo.pack(pady=5)

        tk.Label(self.root, text="Number of Seats").pack()
        self.seats_entry = tk.Entry(self.root)
        self.seats_entry.pack()

        tk.Button(self.root, text="Check Availability", command=self.check_seats).pack(pady=5)
        tk.Button(self.root, text="Proceed to Payment", command=self.payment_page).pack(pady=5)
        tk.Button(self.root, text="View My Bookings", command=self.view_bookings).pack(pady=5)
        tk.Button(self.root, text="Logout", command=self.login_screen).pack(pady=10)

    def load_shows(self):
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT ShowID, Showtime FROM Shows")
        shows = cursor.fetchall()
        conn.close()

        self.show_dict = {f"Show {s[0]} - {s[1]}": s[0] for s in shows}
        self.show_combo["values"] = list(self.show_dict.keys())

    def check_seats(self):
        show_id = self.get_selected_show()
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT AvailableSeats FROM Shows WHERE ShowID=%s", (show_id,))
        seats = cursor.fetchone()[0]
        conn.close()
        messagebox.showinfo("Available Seats", f"Available Seats: {seats}")

    # ---------------- PAYMENT & BOOKING ---------------- #

    def payment_page(self):
        try:
            seats = int(self.seats_entry.get())
        except:
            messagebox.showerror("Error", "Enter valid seats")
            return

        show_id = self.get_selected_show()

        conn = create_connection()
        conn.start_transaction()
        cursor = conn.cursor()

        cursor.execute("SELECT AvailableSeats, price FROM Shows WHERE ShowID=%s FOR UPDATE",
                       (show_id,))
        available, price = cursor.fetchone()

        if available < seats:
            messagebox.showwarning("Warning", "Not enough seats!")
            conn.rollback()
            conn.close()
            return

        total = seats * price

        confirm = messagebox.askyesno("Payment",
                                      f"Total Amount ₹{total}\nConfirm Payment?")
        if confirm:
            cursor.execute("UPDATE Shows SET AvailableSeats=AvailableSeats-%s WHERE ShowID=%s",
                           (seats, show_id))
            cursor.execute("INSERT INTO Bookings (UserID, ShowID, SeatsBooked, TotalAmount) VALUES (%s,%s,%s,%s)",
                           (self.user_id, show_id, seats, total))
            conn.commit()
            messagebox.showinfo("Success", "Booking Successful!")
        else:
            conn.rollback()

        conn.close()

    def view_bookings(self):
        self.clear_screen()

        tk.Label(self.root, text="📜 My Bookings", font=("Arial", 18)).pack(pady=10)

        tree = ttk.Treeview(self.root, columns=("ShowID", "Seats", "Total"), show="headings")
        tree.heading("ShowID", text="Show ID")
        tree.heading("Seats", text="Seats")
        tree.heading("Total", text="Total Amount")
        tree.pack(fill="both", expand=True)

        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT ShowID, SeatsBooked, TotalAmount FROM Bookings WHERE UserID=%s",
                       (self.user_id,))
        for row in cursor.fetchall():
            tree.insert("", tk.END, values=row)
        conn.close()

        tk.Button(self.root, text="Back", command=self.user_dashboard).pack(pady=10)

    # ---------------- ADMIN DASHBOARD ---------------- #

    def admin_dashboard(self):
        self.clear_screen()

        tk.Label(self.root, text="🛠 Admin Dashboard", font=("Arial", 18)).pack(pady=10)

        tree = ttk.Treeview(self.root,
                            columns=("ShowID", "Seats", "Price"),
                            show="headings")
        tree.heading("ShowID", text="Show ID")
        tree.heading("Seats", text="Available Seats")
        tree.heading("Price", text="Price")
        tree.pack(fill="both", expand=True)

        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT ShowID, AvailableSeats, price FROM Shows")
        for row in cursor.fetchall():
            tree.insert("", tk.END, values=row)
        conn.close()

        tk.Button(self.root, text="Logout", command=self.login_screen).pack(pady=10)

    # ---------------- UTILITIES ---------------- #

    def get_selected_show(self):
        return self.show_dict[self.show_combo.get()]

    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

# ---------------- RUN APP ---------------- #

root = tk.Tk()
app = FTMS(root)
root.mainloop()
