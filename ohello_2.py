import json
import os


class Book:
    def __init__(self, title: str, author: str, isbn: str):
        self._title = title
        self._author = author
        self._isbn = isbn
        self._is_borrowed = False

    @property
    def title(self):
        return self._title

    @property
    def author(self):
        return self._author

    @property
    def isbn(self):
        return self._isbn

    @property
    def is_borrowed(self):
        return self._is_borrowed

    @is_borrowed.setter
    def is_borrowed(self, value: bool):
        if isinstance(value, bool):
            self._is_borrowed = value

    def borrow(self):
        if not self._is_borrowed:
            self._is_borrowed = True
            return True
        return False

    def return_book(self):
        if self._is_borrowed:
            self._is_borrowed = False
            return True
        return False

    def __str__(self):
        status = "Borrowed" if self._is_borrowed else "Available"
        return f"Title: {self._title}, Author: {self._author}, ISBN: {self._isbn}, Status: {status}"

    def to_dict(self):
        return {
            "title": self._title,
            "author": self._author,
            "isbn": self._isbn,
            "is_borrowed": self._is_borrowed
        }

    @staticmethod
    def from_dict(data):
        book = Book(data["title"], data["author"], data["isbn"])
        book.is_borrowed = data.get("is_borrowed", False)
        return book


class User:
    def __init__(self, name: str, user_id: str):
        self._name = name
        self._user_id = user_id
        self._borrowed_books_isbns = []

    @property
    def name(self):
        return self._name

    @property
    def user_id(self):
        return self._user_id

    @property
    def borrowed_books_isbns(self):
        return list(self._borrowed_books_isbns)

    def add_borrowed_book_isbn(self, isbn: str):
        if isbn not in self._borrowed_books_isbns:
            self._borrowed_books_isbns.append(isbn)

    def remove_borrowed_book_isbn(self, isbn: str):
        if isbn in self._borrowed_books_isbns:
            self._borrowed_books_isbns.remove(isbn)

    def __str__(self):
        return f"User: {self._name} (ID: {self._user_id}), Borrowed Books: {len(self._borrowed_books_isbns)}"

    def to_dict(self):
        return {
            "name": self._name,
            "user_id": self._user_id,
            "borrowed_books_isbns": self._borrowed_books_isbns
        }

    @staticmethod
    def from_dict(data):
        user = User(data["name"], data["user_id"])
        user._borrowed_books_isbns = data.get("borrowed_books_isbns", [])
        return user


class Library:
    def __init__(self, book_file='books.json', user_file='users.json'):
        self._books = {}
        self._users = {}
        self._data_file_books = book_file
        self._data_file_users = user_file
        self._load_data()

    def _load_data(self):
        try:
            with open(self._data_file_books, 'r') as bf:
                books_data = json.load(bf)
                for b in books_data:
                    book = Book.from_dict(b)
                    self._books[book.isbn] = book
        except FileNotFoundError:
            pass

        try:
            with open(self._data_file_users, 'r') as uf:
                users_data = json.load(uf)
                for u in users_data:
                    user = User.from_dict(u)
                    self._users[user.user_id] = user
        except FileNotFoundError:
            pass

    def _save_data(self):
        with open(self._data_file_books, 'w') as bf:
            json.dump([book.to_dict() for book in self._books.values()], bf, indent=4)
        with open(self._data_file_users, 'w') as uf:
            json.dump([user.to_dict() for user in self._users.values()], uf, indent=4)

    def add_book(self, book: Book):
        if book.isbn in self._books:
            return False
        self._books[book.isbn] = book
        self._save_data()
        return True

    def remove_book(self, isbn: str):
        book = self._books.get(isbn)
        if book and not book.is_borrowed:
            del self._books[isbn]
            self._save_data()
            return True
        return False

    def register_user(self, user: User):
        if user.user_id in self._users:
            return False
        self._users[user.user_id] = user
        self._save_data()
        return True

    def remove_user(self, user_id: str):
        user = self._users.get(user_id)
        if user and not user.borrowed_books_isbns:
            del self._users[user_id]
            self._save_data()
            return True
        return False

    def borrow_book(self, isbn: str, user_id: str):
        book = self._books.get(isbn)
        user = self._users.get(user_id)
        if book and user and not book.is_borrowed:
            if book.borrow():
                user.add_borrowed_book_isbn(isbn)
                self._save_data()
                return True
        return False

    def return_book(self, isbn: str, user_id: str):
        book = self._books.get(isbn)
        user = self._users.get(user_id)
        if book and user and isbn in user.borrowed_books_isbns:
            if book.return_book():
                user.remove_borrowed_book_isbn(isbn)
                self._save_data()
                return True
        return False

    def search_book(self, query: str):
        results = []
        query = query.lower()
        for book in self._books.values():
            if query in book.title.lower() or query in book.author.lower() or query in book.isbn:
                results.append(book)
        return results

    def display_all_books(self, show_available_only=False):
        for book in self._books.values():
            if show_available_only and book.is_borrowed:
                continue
            print(book)

    def display_all_users(self):
        for user in self._users.values():
            print(user)

    def display_user_borrowed_books(self, user_id: str):
        user = self._users.get(user_id)
        if not user:
            print("User not found.")
            return
        for isbn in user.borrowed_books_isbns:
            book = self._books.get(isbn)
            if book:
                print(book)


def main():
    lib = Library()

    menu = """
Library Menu:
1. Add Book
2. Remove Book
3. Register User
4. Remove User
5. Borrow Book
6. Return Book
7. Search Book
8. Display All Books
9. Display All Users
10. Display Borrowed Books by User
0. Exit
"""

    while True:
        print(menu)
        choice = input("Enter choice: ").strip()

        try:
            if choice == "1":
                title = input("Title: ")
                author = input("Author: ")
                isbn = input("ISBN: ")
                success = lib.add_book(Book(title, author, isbn))
                print("✅ Book added." if success else "⚠️ Book already exists.")
            elif choice == "2":
                isbn = input("ISBN to remove: ")
                success = lib.remove_book(isbn)
                print("✅ Book removed." if success else "⚠️ Book not found or is borrowed.")
            elif choice == "3":
                name = input("User Name: ")
                user_id = input("User ID: ")
                success = lib.register_user(User(name, user_id))
                print("✅ User registered." if success else "⚠️ User ID already exists.")
            elif choice == "4":
                user_id = input("User ID to remove: ")
                success = lib.remove_user(user_id)
                print("✅ User removed." if success else "⚠️ User not found or has borrowed books.")
            elif choice == "5":
                isbn = input("Book ISBN to borrow: ")
                user_id = input("User ID: ")
                success = lib.borrow_book(isbn, user_id)
                print("✅ Book borrowed." if success else "⚠️ Could not borrow book.")
            elif choice == "6":
                isbn = input("Book ISBN to return: ")
                user_id = input("User ID: ")
                success = lib.return_book(isbn, user_id)
                print("✅ Book returned." if success else "⚠️ Could not return book.")
            elif choice == "7":
                query = input("Enter title, author, or ISBN to search: ")
                results = lib.search_book(query)
                if results:
                    for book in results:
                        print(book)
                else:
                    print("No matching books found.")
            elif choice == "8":
                lib.display_all_books()
            elif choice == "9":
                lib.display_all_users()
            elif choice == "10":
                user_id = input("Enter user ID: ")
                lib.display_user_borrowed_books(user_id)
            elif choice == "0":
                print("📚 Exiting Library System. Goodbye!")
                break
            else:
                print("⚠️ Invalid choice. Please try again.")
        except Exception as e:
            print(f"❌ An error occurred: {e}")
            
if __name__ == "__main__":
    main()




