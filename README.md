# Pustak – Library Management System

> Created as an early Python project to explore database-driven application development.

**Pustak** is a command-line library management system built using Python and MySQL. It manages books, students, and book transactions while providing voice feedback using text-to-speech.

The system was designed for **संग्रह Library**, where **Pustak** acts as the virtual librarian assistant.

---

## Features

- 📚 Add and manage books
- 👨‍🎓 Register students
- 📖 Issue books
- 📥 Return books
- 🔍 Search books
- 🔍 Search students
- 🗑️ Delete books
- 🗑️ Delete student records
- 📋 Display available books
- 📋 Display registered students
- 📋 View currently issued books
- 🔊 Voice feedback using Text-to-Speech
- 🗄️ Automatic MySQL table creation

---

## Technologies Used

- Python
- MySQL
- mysql-connector-python
- pyttsx3

---

## Project Structure

```
pustak.py
README.md
requirements.txt
```

---

## Getting Started

1. Install the required dependencies.

```bash
pip install -r requirements.txt
```

2. Create a MySQL database named:

```
library
```

3. Update the MySQL credentials inside the project if required.

4. Run the application.

```bash
python pustak.py
```

The required database tables will be created automatically on first launch.

---

## Notes

- This project uses a local MySQL database.
- Replace the placeholder database credentials with your own before running.
- The project is preserved as part of my Python learning journey and demonstrates database integration, CRUD operations, and text-to-speech functionality.

---

## Status

> Archived learning project.
