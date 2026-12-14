import sqlite3
from datetime import datetime


class TodoApp:
    """Command-line Todo application backed by SQLite."""

    def __init__(self, database="todo.db"):
        self.database = database
        self.create_tables()

    def connect(self):
        connection = sqlite3.connect(self.database)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def create_tables(self):
        try:
            with self.connect() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS categories (
                        category_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL UNIQUE COLLATE NOCASE
                    )
                """)
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS tasks (
                        task_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        description TEXT DEFAULT '',
                        category_id INTEGER,
                        status TEXT NOT NULL DEFAULT 'Pending'
                            CHECK (status IN ('Pending', 'Completed')),
                        created_at TEXT NOT NULL,
                        FOREIGN KEY (category_id)
                            REFERENCES categories(category_id)
                            ON DELETE SET NULL
                    )
                """)
        except sqlite3.Error as error:
            print(f"Database setup error: {error}")
            raise

    @staticmethod
    def read_required(prompt):
        value = input(prompt).strip()
        if not value:
            raise ValueError("This field cannot be empty.")
        return value

    @staticmethod
    def read_id(prompt):
        value = input(prompt).strip()
        try:
            number = int(value)
            if number <= 0:
                raise ValueError
            return number
        except ValueError:
            raise ValueError("Please enter a positive whole-number ID.")

    def add_category(self):
        try:
            name = self.read_required("Category name: ")
            with self.connect() as conn:
                conn.execute(
                    "INSERT INTO categories (name) VALUES (?)", (name,)
                )
            print("Category added successfully.")
        except ValueError as error:
            print(f"Input error: {error}")
        except sqlite3.IntegrityError:
            print("A category with that name already exists.")
        except sqlite3.Error as error:
            print(f"Database error: {error}")

    def list_categories(self):
        try:
            with self.connect() as conn:
                rows = conn.execute(
                    "SELECT category_id, name FROM categories ORDER BY name"
                ).fetchall()
            if not rows:
                print("No categories found.")
                return
            print("\n--- Categories ---")
            for row in rows:
                print(f"{row['category_id']}. {row['name']}")
        except sqlite3.Error as error:
            print(f"Database error: {error}")

    def update_category(self):
        try:
            category_id = self.read_id("Category ID to update: ")
            name = self.read_required("New category name: ")
            with self.connect() as conn:
                cursor = conn.execute(
                    "UPDATE categories SET name = ? WHERE category_id = ?",
                    (name, category_id)
                )
            print("Category updated." if cursor.rowcount else "Category not found.")
        except ValueError as error:
            print(f"Input error: {error}")
        except sqlite3.IntegrityError:
            print("A category with that name already exists.")
        except sqlite3.Error as error:
            print(f"Database error: {error}")

    def delete_category(self):
        try:
            category_id = self.read_id("Category ID to delete: ")
            with self.connect() as conn:
                cursor = conn.execute(
                    "DELETE FROM categories WHERE category_id = ?",
                    (category_id,)
                )
            if cursor.rowcount:
                print("Category deleted. Its tasks are now uncategorized.")
            else:
                print("Category not found.")
        except ValueError as error:
            print(f"Input error: {error}")
        except sqlite3.Error as error:
            print(f"Database error: {error}")

    def add_task(self):
        try:
            title = self.read_required("Task title: ")
            description = input("Description (optional): ").strip()
            self.list_categories()
            raw_category = input(
                "Category ID (press Enter for none): "
            ).strip()
            category_id = None
            if raw_category:
                try:
                    category_id = int(raw_category)
                    if category_id <= 0:
                        raise ValueError
                except ValueError:
                    raise ValueError("Category ID must be a positive whole number.")
            with self.connect() as conn:
                if category_id is not None:
                    category = conn.execute(
                        "SELECT 1 FROM categories WHERE category_id = ?",
                        (category_id,)
                    ).fetchone()
                    if category is None:
                        raise ValueError("That category does not exist.")
                conn.execute("""
                    INSERT INTO tasks
                        (title, description, category_id, created_at)
                    VALUES (?, ?, ?, ?)
                """, (title, description, category_id,
                      datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            print("Task added successfully.")
        except ValueError as error:
            print(f"Input error: {error}")
        except sqlite3.Error as error:
            print(f"Database error: {error}")

    def list_tasks(self):
        try:
            self.list_categories()
            raw_category = input(
                "Filter by category ID (press Enter for all tasks): "
            ).strip()
            query = """
                SELECT t.task_id, t.title, t.description, t.status,
                       t.created_at, c.name AS category
                FROM tasks t
                LEFT JOIN categories c ON t.category_id = c.category_id
            """
            params = ()
            if raw_category:
                try:
                    category_id = int(raw_category)
                    if category_id <= 0:
                        raise ValueError
                except ValueError:
                    raise ValueError("Enter a valid positive category ID.")
                query += " WHERE t.category_id = ?"
                params = (category_id,)
            query += " ORDER BY t.task_id"
            with self.connect() as conn:
                rows = conn.execute(query, params).fetchall()
            if not rows:
                print("No tasks found.")
                return
            print("\n--- Tasks ---")
            for row in rows:
                print(f"\nID: {row['task_id']} | {row['status']}")
                print(f"Title: {row['title']}")
                print(f"Description: {row['description'] or '-'}")
                print(f"Category: {row['category'] or 'Uncategorized'}")
                print(f"Created: {row['created_at']}")
        except ValueError as error:
            print(f"Input error: {error}")
        except sqlite3.Error as error:
            print(f"Database error: {error}")

    def update_task(self):
        try:
            task_id = self.read_id("Task ID to update: ")
            title = self.read_required("New title: ")
            description = input("New description (optional): ").strip()
            self.list_categories()
            raw_category = input(
                "New category ID (Enter for uncategorized): "
            ).strip()
            category_id = None
            if raw_category:
                try:
                    category_id = int(raw_category)
                    if category_id <= 0:
                        raise ValueError
                except ValueError:
                    raise ValueError("Category ID must be a positive whole number.")
            with self.connect() as conn:
                if category_id is not None:
                    category = conn.execute(
                        "SELECT 1 FROM categories WHERE category_id = ?",
                        (category_id,)
                    ).fetchone()
                    if category is None:
                        raise ValueError("That category does not exist.")
                cursor = conn.execute("""
                    UPDATE tasks
                    SET title = ?, description = ?, category_id = ?
                    WHERE task_id = ?
                """, (title, description, category_id, task_id))
            print("Task updated." if cursor.rowcount else "Task not found.")
        except ValueError as error:
            print(f"Input error: {error}")
        except sqlite3.Error as error:
            print(f"Database error: {error}")

    def complete_task(self):
        try:
            task_id = self.read_id("Task ID to mark completed: ")
            with self.connect() as conn:
                cursor = conn.execute(
                    "UPDATE tasks SET status = 'Completed' WHERE task_id = ?",
                    (task_id,)
                )
            print("Task marked as completed." if cursor.rowcount else "Task not found.")
        except ValueError as error:
            print(f"Input error: {error}")
        except sqlite3.Error as error:
            print(f"Database error: {error}")

    def delete_task(self):
        try:
            task_id = self.read_id("Task ID to delete: ")
            with self.connect() as conn:
                cursor = conn.execute(
                    "DELETE FROM tasks WHERE task_id = ?", (task_id,)
                )
            print("Task deleted." if cursor.rowcount else "Task not found.")
        except ValueError as error:
            print(f"Input error: {error}")
        except sqlite3.Error as error:
            print(f"Database error: {error}")

    def run(self):
        menu = """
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
"""
        actions = {
            "1": self.add_task,
            "2": self.list_tasks,
            "3": self.update_task,
            "4": self.complete_task,
            "5": self.delete_task,
            "6": self.add_category,
            "7": self.list_categories,
            "8": self.update_category,
            "9": self.delete_category,
        }

        while True:
            print(menu)
            choice = input("Choose an option: ").strip()
            if choice == "0":
                print("Goodbye!")
                break
            action = actions.get(choice)
            if action:
                action()
            else:
                print("Invalid option. Please choose from 0 to 9.")


if __name__ == "__main__":
    try:
        TodoApp().run()
    except sqlite3.Error as error:
        print(f"Could not start the application: {error}")
