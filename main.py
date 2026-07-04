import mysql.connector
from mysql.connector import Error
import datetime
import pyttsx3

engine = pyttsx3.init()
engine.setProperty('rate', 120)
voices = engine.getProperty('voices')
engine.setProperty('voice',voices[1].id)

def text_to_speech(text):
    engine.say(str(text))
    engine.runAndWait()

def create_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="mysql_password",
            database="library"
        )
        if connection.is_connected():
            print("Connected to MySQL")
            text_to_speech("Connected to server")
        return connection
    except Error as e:
        print("Error:", e)
        return None

def execute_query(connection, query):
    cursor = connection.cursor()
    cursor.execute(query)
    connection.commit()

def create_tables(connection):
    execute_query(connection, """
        CREATE TABLE IF NOT EXISTS books (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(255),
            author VARCHAR(255),
            quantity INT,
            availability INT
        )
    """)
    execute_query(connection, """
        CREATE TABLE IF NOT EXISTS students (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255),
            class VARCHAR(10),
            section VARCHAR(10),
            roll_no INT,
            student_id VARCHAR(20) UNIQUE
        )
    """)
    execute_query(connection, """
        CREATE TABLE IF NOT EXISTS transactions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            book_id INT,
            student_id INT,
            issue_date DATE,
            return_date DATE,
            FOREIGN KEY (book_id) REFERENCES books(id),
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)

def add_book(connection, title, author, quantity):
    execute_query(connection,
        f"INSERT INTO books (title,author,quantity,availability) "
        f"VALUES ('{title}','{author}',{quantity},{quantity})"
    )

def register_student(connection, name, class_name, section, roll_no):
    sid = f"{class_name}-{section}-{roll_no}"
    execute_query(connection,
        f"INSERT INTO students (name,class,section,roll_no,student_id) "
        f"VALUES ('{name}','{class_name}','{section}',{roll_no},'{sid}')"
    )

def issue_book(connection, book_id, student_id):
    cursor = connection.cursor()
    cursor.execute(f"SELECT availability FROM books WHERE id={book_id}")
    data = cursor.fetchone()

    if data and data[0] > 0:
        execute_query(connection,
            f"UPDATE books SET availability=availability-1 WHERE id={book_id}"
        )
        today = datetime.date.today()
        execute_query(connection,
            f"INSERT INTO transactions (book_id,student_id,issue_date,return_date) "
            f"VALUES ({book_id},{student_id},'{today}',NULL)"
        )
        print("Book issued successfully.")
        text_to_speech("Book issued successfully")
    else:
        print("Book not available")
        text_to_speech("Book not available")

def display_books(connection):
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM books")
    for row in cursor.fetchall():
        print("----------------------------")
        print("Book ID     :", row[0])
        print("Title       :", row[1])
        print("Author      :", row[2])
        print("Quantity    :", row[3])
        print("Available   :", row[4])

def display_students(connection):
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM students")
    for row in cursor.fetchall():
        print("----------------------------")
        print("Student ID  :", row[0])
        print("Name        :", row[1])
        print("Class       :", row[2])
        print("Section     :", row[3])
        print("Roll No     :", row[4])
        print("Library ID  :", row[5])

def return_book(connection, book_id, student_id):
    cursor = connection.cursor()

    cursor.execute(
        f"""SELECT id FROM transactions
        WHERE book_id={book_id}
        AND student_id={student_id}
        AND return_date IS NULL"""
    )

    transaction = cursor.fetchone()

    if transaction:
        today = datetime.date.today()

        execute_query(connection,
            f"UPDATE transactions SET return_date='{today}' WHERE id={transaction[0]}"
        )

        execute_query(connection,
            f"UPDATE books SET availability=availability+1 WHERE id={book_id}"
        )

        print("Book Returned Successfully.")
        text_to_speech("Book returned successfully")

    else:
        print("No issued book found.")
        text_to_speech("No issued book found")

def display_issued_books(connection):
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
        transactions.id,
        books.title,
        students.name,
        transactions.issue_date

        FROM transactions

        JOIN books
        ON books.id = transactions.book_id

        JOIN students
        ON students.id = transactions.student_id

        WHERE transactions.return_date IS NULL
    """)

    rows = cursor.fetchall()

    if rows:
        print("\nIssued Books\n")

        for row in rows:
            print("-----------------------------")
            print("Transaction ID :", row[0])
            print("Book           :", row[1])
            print("Student        :", row[2])
            print("Issue Date     :", row[3])

    else:
        print("No books are currently issued.")

def delete_book(connection, book_id):

    cursor = connection.cursor()

    cursor.execute(
        f"""SELECT *
        FROM transactions
        WHERE book_id={book_id}
        AND return_date IS NULL"""
    )

    issued = cursor.fetchone()

    if issued:
        print("Book is currently issued.")
        text_to_speech("Book is currently issued")
        return

    execute_query(
        connection,
        f"DELETE FROM books WHERE id={book_id}"
    )

    print("Book deleted successfully.")
    text_to_speech("Book deleted successfully")

def search_book(connection, title):
    cursor = connection.cursor()

    cursor.execute(
        f"SELECT * FROM books WHERE title LIKE '%{title}%'"
    )

    books = cursor.fetchall()

    if books:

        print("\nBooks Found\n")

        for row in books:
            print("--------------------------")
            print("ID           :", row[0])
            print("Title        :", row[1])
            print("Author       :", row[2])
            print("Quantity     :", row[3])
            print("Available    :", row[4])

    else:
        print("Book not found.")
        text_to_speech("Book not found")

def search_student(connection, name):

    cursor = connection.cursor()

    cursor.execute(
        f"SELECT * FROM students WHERE name LIKE '%{name}%'"
    )

    students = cursor.fetchall()

    if students:

        for row in students:
            print("-----------------------")
            print("ID         :", row[0])
            print("Name       :", row[1])
            print("Class      :", row[2])
            print("Section    :", row[3])
            print("Roll No    :", row[4])
            print("Student ID :", row[5])

    else:
        print("Student not found.")

def delete_student(connection, student_id):

    cursor = connection.cursor()

    # Check if student exists
    cursor.execute(f"SELECT * FROM students WHERE id={student_id}")

    if cursor.fetchone() is None:
        print("Student not found.")
        text_to_speech("Student not found")
        return

    # Check if student has any issued book
    cursor.execute(
        f"""SELECT *
        FROM transactions
        WHERE student_id={student_id}
        AND return_date IS NULL"""
    )

    if cursor.fetchone():
        print("Student has an issued book.")
        text_to_speech("Student has an issued book")
        return

    execute_query(
        connection,
        f"DELETE FROM students WHERE id={student_id}"
    )

    print("Student deleted successfully.")
    text_to_speech("Student deleted successfully")

def main():
    print("📚 Welcome to संग्रह Library")
    print("👋 Hello, this is Pustak, your library assistant.")
    text_to_speech("Hello, this is Pustak, your library assistant.")
    connection = create_connection()
    if not connection:
        return

    create_tables(connection)

    while True:
        print("\n1.Add Book\n2.Register Student\n3.Issue Book\n4.Show Books\n5.Show Students\n6.Return books\n7. Show Issued Books\n8. Search Book \n9. Delete Student\n10. Delete Book\n11. Search Student\n12. Exit")
        choice = input("Enter choice: ")

        if choice == '1':
            add_book(connection, input("Title: "), input("Author: "), int(input("Qty: ")))
            print("Book Added.")
            text_to_speech("Book Added")

        elif choice == '2':
            register_student(connection,
                input("Name: "), input("Class: "), input("Section: "), int(input("Roll: "))
            )
            text_to_speech("Student added to records.")
            print("Student added to records.")

        elif choice == '3':
            issue_book(connection, int(input("Book ID: ")), int(input("Student ID: ")))
            text_to_speech("The book has been issued successfully.")
            print("Book issued. ")

        elif choice == '4':
            text_to_speech("Searching for the book.")
            print("These are the books in library : \n")
            text_to_speech("These are the books available in the library.")
            display_books(connection)


        elif choice == '5':
            text_to_speech("Searching for the student.")
            print("These are the students registerd in library records : \n")
            text_to_speech("These are the students registerd in library records.")
            display_students(connection)

        elif choice == '6':
            text_to_speech("Returning book.")
            return_book(
                connection,
                int(input("Book ID : ")),
                int(input("Student ID : "))
            )

        elif choice == '7':
            text_to_speech("Opening library records.")
            print("These are the books currently issued.\n")
            text_to_speech("These are the books currently issued.")
            display_issued_books(connection)

        elif choice == '8':
            text_to_speech("Searching for the book.")
            title = input("Enter Book Name : ")
            search_book(connection, title)

        elif choice == '9':
            text_to_speech("Deleting student record.")
            delete_student(
                connection,
                int(input("Student ID : "))
            )

        elif choice == '10':
            text_to_speech("Deleting book record.")
            delete_book(
                connection,
                int(input("Book ID : "))
            )

        elif choice == '11':
            text_to_speech("Searching for student.")
            search_student(
                connection,
                input("Enter Student Name : ")
            )

        elif choice == '12':
            text_to_speech("Thank you!")
            print("Thank you for using संग्रह library system")
            break

        else:
            print("Invalid choice")
            text_to_speech("Invalid choice. Please try again.")
    connection.close()

if __name__ == "__main__":
    main()