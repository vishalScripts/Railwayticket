import os
import csv
import pandas as pd
import matplotlib.pyplot as plt

TRAINS_FILE = "trains.csv"
BOOKINGS_FILE = "bookings.csv"

adminPassConst = 12345

def adminPassCheck():
    adminPass = int(input("Enter Admin password to continue"))
    if (adminPass != adminPassConst):
        print("Wrong -- Password")
        main_menu()

def init_files():
    # Create trains file if it does not exist
    if not os.path.exists(TRAINS_FILE):
        with open(TRAINS_FILE, "w") as f:
            writer = csv.writer(f)
            writer.writerow(["TrainNo", "TrainName", "Source", "Destination", "TotalSeats", "Fare"])
    # Create bookings file if it does not exist
    if not os.path.exists(BOOKINGS_FILE):
        with open(BOOKINGS_FILE, "w") as f:
            writer = csv.writer(f)
            writer.writerow(["PNR", "PassengerName", "Age", "TrainNo", "SeatsBooked", "Amount"])

def load_trains():
    return pd.read_csv(TRAINS_FILE)

def load_bookings():
    return pd.read_csv(BOOKINGS_FILE)

def save_trains(df):
    df.to_csv(TRAINS_FILE, index=False)

def save_bookings(df):
    df.to_csv(BOOKINGS_FILE, index=False)

def add_train():
    adminPassCheck()
    
    print("\n--- Add New Train ---")
    train_no = input("Enter Train Number: ")
    train_name = input("Enter Train Name: ")
    source = input("Enter Source Station: ")
    destination = input("Enter Destination Station: ")
    total_seats = input("Enter Total Seats: ")
    fare = input("Enter Fare per Seat: ")

    df = load_trains()
    # Check for duplicate train number
    if not df.empty and train_no in df["TrainNo"].astype(str).values:
        print("Train with this number already exists!")
        return

    new_row = {
        "TrainNo": train_no,
        "TrainName": train_name,
        "Source": source,
        "Destination": destination,
        "TotalSeats": int(total_seats),
        "Fare": float(fare),
    }
    
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)

    save_trains(df)
    print("Train added successfully.")

def view_trains():
    print("\n--- Available Trains ---")
    df = load_trains()
    if df.empty:
        print("No trains found.")
        return
    print(df.to_string(index=False))

def get_available_seats(train_no):
    trains_df = load_trains()
    bookings_df = load_bookings()

    if trains_df.empty:
        return None

    trains_df["TrainNo"] = trains_df["TrainNo"].astype(str)
    if not bookings_df.empty:
        bookings_df["TrainNo"] = bookings_df["TrainNo"].astype(str)

    train = trains_df[trains_df["TrainNo"] == str(train_no)]
    if train.empty:
        return None

    total_seats = int(train.iloc[0]["TotalSeats"])

    # Sum of already booked seats for this train
    if bookings_df.empty:
        booked = 0
    else:
        booked = bookings_df[bookings_df["TrainNo"] == str(train_no)]["SeatsBooked"].sum()

    return total_seats - int(booked)

def book_ticket():
    print("\n--- Book Ticket ---")
    df_trains = load_trains()
    if df_trains.empty:
        print("No trains available. Please ask admin to add trains first.")
        return

    print(df_trains[["TrainNo", "TrainName", "Source", "Destination", "Fare"]].to_string(index=False))

    train_no = input("Enter Train Number to book: ")
    available = get_available_seats(train_no)
    if available is None:
        print("Invalid Train Number.")
        return

    print("Available seats: ", available)
    if available <= 0:
        print("Sorry, no seats available on this train.")
        return

    passenger_name = input("Enter Passenger Name: ")
    age = int(input("Enter Age: "))
    seats_to_book = int(input("Enter number of seats to book: "))

    if seats_to_book <= 0:
        print("Seats to book must be positive.")
        return
    if seats_to_book > available:
        print("Cannot book more than available seats.")
        return

    trains_df = load_trains()
    trains_df["TrainNo"] = trains_df["TrainNo"].astype(str)
    train = trains_df[trains_df["TrainNo"] == str(train_no)].iloc[0]
    fare = float(train["Fare"])
    amount = fare * seats_to_book

    # Create PNR as simple incremental number
    bookings_df = load_bookings()
    if bookings_df.empty:
        next_pnr = 1001
    else:
        next_pnr = int(bookings_df["PNR"].max()) + 1

    new_booking = {
        "PNR": next_pnr,
        "PassengerName": passenger_name,
        "Age": age,
        "TrainNo": str(train_no),
        "SeatsBooked": seats_to_book,
        "Amount": amount
    }

    bookings_df = bookings_df._append(new_booking, ignore_index=True)
    save_bookings(bookings_df)
    print("Ticket booked successfully.")
    print("Your PNR is:", next_pnr)
    print("Total amount to be paid: Rs.", amount)

def view_bookings():
    adminPassCheck()

    print("\n--- All Bookings ---")
    df = load_bookings()
    if df.empty:
        print("No bookings found.")
        return
    print(df.to_string(index=False))

def search_booking():
    print("\n--- Search Booking by PNR ---")
    pnr = input("Enter PNR: ")
    df = load_bookings()
    if df.empty:
        print("No bookings found.")
        return
    df["PNR"] = df["PNR"].astype(str)
    result = df[df["PNR"] == str(pnr)]
    if result.empty:
        print("No booking found with this PNR.")
    else:
        print(result.to_string(index=False))

def cancel_booking():
    print("\n--- Cancel Booking ---")
    pnr = input("Enter PNR to cancel: ")
    df = load_bookings()
    if df.empty:
        print("No bookings file found.")
        return
    df["PNR"] = df["PNR"].astype(str)
    if pnr not in df["PNR"].values:
        print("PNR not found.")
        return

    # Remove the booking
    df = df[df["PNR"] != str(pnr)]
    save_bookings(df)
    print("Booking cancelled successfully.")

def show_booking_statistics():
    print("\n--- Booking Statistics (Graph) ---")
    bookings_df = load_bookings()
    trains_df = load_trains()
    if bookings_df.empty:
        print("No bookings done yet. Statistics not available.")
        return

    # Group by TrainNo and count total seats booked
    summary = bookings_df.groupby("TrainNo")["SeatsBooked"].sum().reset_index()
    trains_df["TrainNo"] = trains_df["TrainNo"].astype(str)
    summary["TrainNo"] = summary["TrainNo"].astype(str)

    # Merge to get train names
    merged = pd.merge(summary, trains_df[["TrainNo", "TrainName"]], on="TrainNo", how="left")

    plt.figure()
    plt.bar(merged["TrainName"], merged["SeatsBooked"])
    plt.xlabel("Train Name")
    plt.ylabel("Total Seats Booked")
    plt.title("Seats Booked per Train")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

def main_menu():
    init_files()
    while True:
        print("\n===============================")
        print(" Railway Ticket Booking System")
        print("===============================")
        print("1. Add New Train (Admin)")
        print("2. View All Trains")
        print("3. Book Ticket")
        print("4. View All Bookings (Admin)")
        print("5. Search Booking by PNR")
        print("6. Cancel Booking")
        print("7. Show Booking Statistics (Matplotlib)")
        print("8. Exit")
        choice = input("Enter your choice (1-8): ")

        if choice == "1":
            add_train()
        elif choice == "2":
            view_trains()
        elif choice == "3":
            book_ticket()
        elif choice == "4":
            view_bookings()
        elif choice == "5":
            search_booking()
        elif choice == "6":
            cancel_booking()
        elif choice == "7":
            show_booking_statistics()
        elif choice == "8":
            print("Thank you for using Railway Ticket Booking System.")
            break
        else:
            print("Invalid choice. Please enter a number between 1 and 8.")

if __name__ == "__main__":
    main_menu()
