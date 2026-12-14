Todo Command Line App using SQLite

Project Description

The Todo Command Line App is a Python-based task management application that allows users to create, view, update, complete, and delete tasks. It uses SQLite to store task details permanently and supports organizing tasks into different categories.

This project is developed using Object-Oriented Programming (OOP) concepts, database operations, and exception handling.

Features

- Add new tasks.
- View all tasks.
- Update existing tasks.
- Delete tasks.
- Mark tasks as completed.
- Create and manage categories.
- Filter tasks based on categories.
- Store task information using SQLite.
- Handle invalid inputs and database errors.

Technologies Used

- Programming Language: Python
- Database: SQLite
- Concepts: Object-Oriented Programming (OOP)
- Database Operations: SQL (CRUD)
- Error Handling: Try-Except

Project Structure

TodoApp/
│
├── todo_app.py
├── README.md
└── .gitignore

The "todo.db" database file is created automatically when the application runs.

Installation and Setup

Step 1: Clone the Repository

git clone https://github.com/suruthi-the-maker/TodoApp.git

Step 2: Open the Project Folder

cd TodoApp

Step 3: Run the Application

python todo_app.py

No additional Python packages are required because SQLite is included in Python's standard library.

Application Menu

========== TODO APP ==========

1. Add task
2. View tasks
3. Update task
4. Complete task
5. Delete task
6. Add category
7. View categories
8. Update category
9. Delete category
0. Exit

Database Design

The application uses two SQLite tables:

Categories

- category_id
- name

Tasks

- task_id
- title
- description
- category_id
- status
- created_at

A one-to-many relationship connects categories and tasks.

Learning Outcomes

- Understanding Python classes and objects.
- Implementing CRUD operations.
- Working with SQLite databases.
- Understanding SQL queries.
- Implementing exception handling.
- Developing command-line applications.

Future Enhancements

- Add task search functionality.
- Add task priority levels.
- Add due dates and reminders.
- Create a graphical user interface.

