
"""
PustakaKita - Server REST API Modern
Menggunakan Flask dan Menerapkan Konsep Object-Oriented Programming (OOP):
- Class and Object: Objek Buku, Anggota, dan Transaksi Sirkulasi
- Encapsulation: Atribut private (__attribute) dengan properti getter/setter
- Inheritance: Member mewarisi Person, Book mewarisi LibraryItem
- Polymorphism: Method get_details() di-override oleh sub-class
"""

import os
import json
from flask import Flask, jsonify, request
from datetime import datetime, timedelta

app = Flask(__name__)
PORT = int(os.environ.get("PORT", 5000))
DB_FILE = os.path.join(os.path.dirname(__file__), "pustakakita_db.json")

# ==================== OOP CONCEPTS ====================

# 1. Base Class representing Person (Inheritance parent)
class Person:
    def __init__(self, name: str, phone: str, email: str):
        # 2. Encapsulation: Private attributes with double underscore prefix
        self.__name = name
        self.__phone = phone
        self.__email = email

    # Encapsulation: Getter and Setter methods using decorators
    @property
    def name(self) -> str:
        return self.__name

    @name.setter
    def name(self, val: str):
        self.__name = val

    @property
    def phone(self) -> str:
        return self.__phone

    @phone.setter
    def phone(self, val: str):
        self.__phone = val

    @property
    def email(self) -> str:
        return self.__email

    @email.setter
    def email(self, val: str):
        self.__email = val


# Inheritance: Member inherits from Person
class Member(Person):
    def __init__(self, member_id: str, name: str, phone: str, email: str, join_date: str):
        # Call constructor of parent class (Person)
        super().__init__(name, phone, email)
        self.__member_id = member_id
        self.__join_date = join_date

    @property
    def member_id(self) -> str:
        return self.__member_id

    @property
    def join_date(self) -> str:
        return self.__join_date

    # Object serialization to Dictionary
    def to_dict(self) -> dict:
        return {
            "id": self.member_id,
            "name": self.name,
            "phone": self.phone,
            "email": self.email,
            "joinDate": self.join_date
        }


# Polymorphism & Inheritance: Base class for Library Items
class LibraryItem:
    def __init__(self, item_id: str, title: str, category: str):
        self.__item_id = item_id
        self.__title = title
        self.__category = category

    @property
    def item_id(self) -> str:
        return self.__item_id

    @property
    def title(self) -> str:
        return self.__title

    @property
    def category(self) -> str:
        return self.__category

    # Polymorphism: Method to be overridden in subclasses
    def get_details(self) -> str:
        return f"Item Perpustakaan: {self.title} (Kategori: {self.category})"


# Inheritance: Book inherits from LibraryItem
class Book(LibraryItem):
    def __init__(self, item_id: str, title: str, author: str, category: str, total_copies: int, available_copies: int, shelf_location: str):
        super().__init__(item_id, title, category)
        self.__author = author
        self.__total_copies = total_copies
        self.__available_copies = available_copies
        self.__shelf_location = shelf_location

    @property
    def author(self) -> str:
        return self.__author

    @author.setter
    def author(self, val: str):
        self.__author = val

    @property
    def total_copies(self) -> int:
        return self.__total_copies

    @total_copies.setter
    def total_copies(self, val: int):
        self.__total_copies = val

    @property
    def available_copies(self) -> int:
        return self.__available_copies

    @available_copies.setter
    def available_copies(self, val: int):
        self.__available_copies = val

    @property
    def shelf_location(self) -> str:
        return self.__shelf_location

    @shelf_location.setter
    def shelf_location(self, val: str):
        self.__shelf_location = val

    # Polymorphism Override: Custom details implementation for Books
    def get_details(self) -> str:
        return f"Buku '{self.title}' oleh {self.author} di {self.shelf_location}. Tersedia {self.available_copies}/{self.total_copies} eksemplar."

    def to_dict(self) -> dict:
        return {
            "id": self.item_id,
            "title": self.title,
            "author": self.author,
            "category": self.category,
            "totalCopies": self.total_copies,
            "availableCopies": self.available_copies,
            "shelfLocation": self.shelf_location
        }


class Loan:
    def __init__(self, loan_id: str, book_id: str, book_title: str, member_id: str, member_name: str, borrow_date: str, due_date: str, status: str, fine_amount: int):
        self.__loan_id = loan_id
        self.__book_id = book_id
        self.__book_title = book_title
        self.__member_id = member_id
        self.__member_name = member_name
        self.__borrow_date = borrow_date
        self.__due_date = due_date
        self.__status = status
        self.__fine_amount = fine_amount

    @property
    def loan_id(self) -> str: return self.__loan_id
    @property
    def book_id(self) -> str: return self.__book_id
    @property
    def book_title(self) -> str: return self.__book_title
    @property
    def member_id(self) -> str: return self.__member_id
    @property
    def member_name(self) -> str: return self.__member_name
    @property
    def borrow_date(self) -> str: return self.__borrow_date
    @property
    def due_date(self) -> str: return self.__due_date
    @property
    def status(self) -> str: return self.__status
    @status.setter
    def status(self, val: str): self.__status = val
    @property
    def fine_amount(self) -> int: return self.__fine_amount
    @fine_amount.setter
    def fine_amount(self, val: int): self.__fine_amount = val

    def to_dict(self) -> dict:
        return {
            "id": self.loan_id,
            "bookId": self.book_id,
            "bookTitle": self.book_title,
            "memberId": self.member_id,
            "memberName": self.member_name,
            "borrowDate": self.borrow_date,
            "dueDate": self.due_date,
            "status": self.status,
            "fineAmount": self.fine_amount
        }


# ==================== DATABASE MANAGER (OOP) ====================
class DatabaseManager:
    def __init__(self, db_file: str):
        self.db_file = db_file
        self.books = []
        self.members = []
        self.loans = []
        self.load_initial_data()

    def load_initial_data(self):
        if not os.path.exists(self.db_file):
            default_books = [
                {"id": "B001", "title": "Algoritma & Pemrograman C++", "author": "Budi Raharjo", "category": "Teknologi", "totalCopies": 5, "availableCopies": 4, "shelfLocation": "Rak T-12"},
                {"id": "B002", "title": "Laskar Pelangi", "author": "Andrea Hirata", "category": "Fiksi", "totalCopies": 3, "availableCopies": 3, "shelfLocation": "Rak F-02"},
                {"id": "B003", "title": "Bumi Manusia", "author": "Pramoedya Ananta Toer", "category": "Sastra", "totalCopies": 4, "availableCopies": 2, "shelfLocation": "Rak S-05"},
                {"id": "B004", "title": "Pengantar Fisika Kuantum", "author": "Dr. Eng. Sutopo", "category": "Sains", "totalCopies": 2, "availableCopies": 2, "shelfLocation": "Rak S-09"},
                {"id": "B005", "title": "Sejarah Nusantara Terlengkap", "author": "Prof. Slamet Muljana", "category": "Sejarah", "totalCopies": 3, "availableCopies": 2, "shelfLocation": "Rak H-03"},
                {"id": "B006", "title": "Biografi B.J. Habibie", "author": "A. Makmur Makka", "category": "Biografi", "totalCopies": 2, "availableCopies": 2, "shelfLocation": "Rak B-01"}
            ]
            default_members = [
                {"id": "M001", "name": "Aditya Pratama", "phone": "081234567890", "email": "aditya@student.id", "joinDate": "2026-01-10"},
                {"id": "M002", "name": "Indah Lestari", "phone": "082345678901", "email": "indah@student.id", "joinDate": "2026-02-15"},
                {"id": "M003", "name": "Rian Hidayat", "phone": "083456789012", "email": "rian@student.id", "joinDate": "2026-03-01"}
            ]
            default_loans = [
                {"id": "L001", "bookId": "B001", "bookTitle": "Algoritma & Pemrograman C++", "memberId": "M001", "memberName": "Aditya Pratama", "borrowDate": "2026-07-10", "dueDate": "2026-07-17", "status": "Terlambat", "fineAmount": 8000},
                {"id": "L002", "bookId": "B003", "bookTitle": "Bumi Manusia", "memberId": "M002", "memberName": "Indah Lestari", "borrowDate": "2026-07-18", "dueDate": "2026-07-25", "status": "Dipinjam", "fineAmount": 0},
                {"id": "L003", "bookId": "B005", "bookTitle": "Sejarah Nusantara Terlengkap", "memberId": "M003", "memberName": "Rian Hidayat", "borrowDate": "2026-07-19", "dueDate": "2026-07-26", "status": "Dipinjam", "fineAmount": 0}
            ]
            self.save_to_file({"books": default_books, "members": default_members, "loans": default_loans})

        try:
            with open(self.db_file, "r") as f:
                data = json.load(f)
        except Exception:
            data = {"books": [], "members": [], "loans": []}

        # Instansiasi objek Buku dari data JSON
        self.books = []
        for b in data.get("books", []):
            self.books.append(Book(b["id"], b["title"], b["author"], b["category"], b["totalCopies"], b["availableCopies"], b["shelfLocation"]))

        # Instansiasi objek Anggota dari data JSON
        self.members = []
        for m in data.get("members", []):
            self.members.append(Member(m["id"], m["name"], m["phone"], m["email"], m["joinDate"]))

        # Instansiasi objek Transaksi dari data JSON
        self.loans = []
        for l in data.get("loans", []):
            self.loans.append(Loan(l["id"], l["bookId"], l["bookTitle"], l["memberId"], l["memberName"], l["borrowDate"], l["dueDate"], l["status"], l["fineAmount"]))

    def save(self):
        data = {
            "books": [b.to_dict() for b in self.books],
            "members": [m.to_dict() for m in self.members],
            "loans": [l.to_dict() for l in self.loans]
        }
        self.save_to_file(data)

    def save_to_file(self, data):
        with open(self.db_file, "w") as f:
            json.dump(data, f, indent=4)

    def reset_to_default(self):
        default_books = [
            {"id": "B001", "title": "Algoritma & Pemrograman C++", "author": "Budi Raharjo", "category": "Teknologi", "totalCopies": 5, "availableCopies": 4, "shelfLocation": "Rak T-12"},
            {"id": "B002", "title": "Laskar Pelangi", "author": "Andrea Hirata", "category": "Fiksi", "totalCopies": 3, "availableCopies": 3, "shelfLocation": "Rak F-02"},
            {"id": "B003", "title": "Bumi Manusia", "author": "Pramoedya Ananta Toer", "category": "Sastra", "totalCopies": 4, "availableCopies": 2, "shelfLocation": "Rak S-05"},
            {"id": "B004", "title": "Pengantar Fisika Kuantum", "author": "Dr. Eng. Sutopo", "category": "Sains", "totalCopies": 2, "availableCopies": 2, "shelfLocation": "Rak S-09"},
            {"id": "B005", "title": "Sejarah Nusantara Terlengkap", "author": "Prof. Slamet Muljana", "category": "Sejarah", "totalCopies": 3, "availableCopies": 2, "shelfLocation": "Rak H-03"},
            {"id": "B006", "title": "Biografi B.J. Habibie", "author": "A. Makmur Makka", "category": "Biografi", "totalCopies": 2, "availableCopies": 2, "shelfLocation": "Rak B-01"}
        ]
        default_members = [
            {"id": "M001", "name": "Aditya Pratama", "phone": "081234567890", "email": "aditya@student.id", "joinDate": "2026-01-10"},
            {"id": "M002", "name": "Indah Lestari", "phone": "082345678901", "email": "indah@student.id", "joinDate": "2026-02-15"},
            {"id": "M003", "name": "Rian Hidayat", "phone": "083456789012", "email": "rian@student.id", "joinDate": "2026-03-01"}
        ]
        default_loans = [
            {"id": "L001", "bookId": "B001", "bookTitle": "Algoritma & Pemrograman C++", "memberId": "M001", "memberName": "Aditya Pratama", "borrowDate": "2026-07-10", "dueDate": "2026-07-17", "status": "Terlambat", "fineAmount": 8000},
            {"id": "L002", "bookId": "B003", "bookTitle": "Bumi Manusia", "memberId": "M002", "memberName": "Indah Lestari", "borrowDate": "2026-07-18", "dueDate": "2026-07-25", "status": "Dipinjam", "fineAmount": 0},
            {"id": "L003", "bookId": "B005", "bookTitle": "Sejarah Nusantara Terlengkap", "memberId": "M003", "memberName": "Rian Hidayat", "borrowDate": "2026-07-19", "dueDate": "2026-07-26", "status": "Dipinjam", "fineAmount": 0}
        ]
        self.save_to_file({"books": default_books, "members": default_members, "loans": default_loans})
        self.load_initial_data()


db_manager = DatabaseManager(DB_FILE)

# ==================== FLASK REST API ROUTING ====================

@app.route("/api/status", methods=["GET"])
def get_status():
    return jsonify({"status": "running", "database": "PustakaKita Server"})

@app.route("/api/reset", methods=["POST"])
def reset_database():
    db_manager.reset_to_default()
    return jsonify({"success": True, "message": "Database berhasil di-reset ke data awal"}), 200

# --- BOOK ENDPOINTS (CRUD) ---
@app.route("/api/books", methods=["GET"])
def get_books():
    return jsonify([b.to_dict() for b in db_manager.books])

@app.route("/api/books", methods=["POST"])
def add_book():
    data = request.json
    new_id = f"B{len(db_manager.books) + 1:03d}"
    while any(b.item_id == new_id for b in db_manager.books):
        import random
        new_id = f"B{random.randint(100, 999)}"

    new_book = Book(
        new_id,
        data["title"],
        data["author"],
        data["category"],
        int(data["totalCopies"]),
        int(data["totalCopies"]),
        data["shelfLocation"]
    )
    db_manager.books.append(new_book)
    db_manager.save()
    return jsonify(new_book.to_dict()), 201

@app.route("/api/books/<book_id>", methods=["PUT"])
def update_book(book_id):
    data = request.json
    book = next((b for b in db_manager.books if b.item_id == book_id), None)
    if not book:
        return jsonify({"error": "Buku tidak ditemukan"}), 404

    book.title = data.get("title", book.title)
    book.author = data.get("author", book.author)
    book.category = data.get("category", book.category)
    
    # Menyesuaikan jumlah ketersediaan kopi buku saat total copy diperbarui
    old_total = book.total_copies
    new_total = int(data.get("totalCopies", book.total_copies))
    diff = new_total - old_total
    book.total_copies = new_total
    book.available_copies = max(0, book.available_copies + diff)
    book.shelf_location = data.get("shelfLocation", book.shelf_location)

    db_manager.save()
    return jsonify(book.to_dict())

@app.route("/api/books/<book_id>", methods=["DELETE"])
def delete_book(book_id):
    book = next((b for b in db_manager.books if b.item_id == book_id), None)
    if not book:
        return jsonify({"error": "Buku tidak ditemukan"}), 404

    # Validasi apakah buku sedang dipinjam
    is_borrowed = any(l.book_id == book_id and l.status != "Kembali" for l in db_manager.loans)
    if is_borrowed:
        return jsonify({"error": "Buku sedang dipinjam oleh anggota dan tidak bisa dihapus"}), 400

    db_manager.books = [b for b in db_manager.books if b.item_id != book_id]
    db_manager.save()
    return jsonify({"success": True})


# --- MEMBER ENDPOINTS (CRUD) ---
@app.route("/api/members", methods=["GET"])
def get_members():
    return jsonify([m.to_dict() for m in db_manager.members])

@app.route("/api/members", methods=["POST"])
def add_member():
    data = request.json
    new_id = f"M{len(db_manager.members) + 1:03d}"
    while any(m.member_id == new_id for m in db_manager.members):
        import random
        new_id = f"M{random.randint(100, 999)}"

    new_member = Member(
        new_id,
        data["name"],
        data["phone"],
        data["email"],
        datetime.now().strftime("%Y-%m-%d")
    )
    db_manager.members.append(new_member)
    db_manager.save()
    return jsonify(new_member.to_dict()), 201

@app.route("/api/members/<member_id>", methods=["PUT"])
def update_member(member_id):
    data = request.json
    member = next((m for m in db_manager.members if m.member_id == member_id), None)
    if not member:
        return jsonify({"error": "Anggota tidak ditemukan"}), 404

    member.name = data.get("name", member.name)
    member.phone = data.get("phone", member.phone)
    member.email = data.get("email", member.email)

    db_manager.save()
    return jsonify(member.to_dict())

@app.route("/api/members/<member_id>", methods=["DELETE"])
def delete_member(member_id):
    member = next((m for m in db_manager.members if m.member_id == member_id), None)
    if not member:
        return jsonify({"error": "Anggota tidak ditemukan"}), 404

    has_loans = any(l.member_id == member_id and l.status != "Kembali" for l in db_manager.loans)
    if has_loans:
        return jsonify({"error": "Anggota ini masih memiliki buku yang dipinjam"}), 400

    db_manager.members = [m for m in db_manager.members if m.member_id != member_id]
    db_manager.save()
    return jsonify({"success": True})


# --- LOAN ENDPOINTS (CRUD / Sirkulasi) ---
@app.route("/api/loans", methods=["GET"])
def get_loans():
    # Hitung denda denda keterlambatan secara dinamis untuk sirkulasi aktif (Rp 2.000 / hari)
    today = datetime.now().date()
    for l in db_manager.loans:
        if l.status != "Kembali":
            try:
                due = datetime.strptime(l.due_date, "%Y-%m-%d").date()
                if due < today:
                    l.status = "Terlambat"
                    l.fine_amount = (today - due).days * 2000
                else:
                    l.status = "Dipinjam"
                    l.fine_amount = 0
            except Exception:
                pass
    db_manager.save()
    return jsonify([l.to_dict() for l in db_manager.loans])

@app.route("/api/loans", methods=["POST"])
def add_loan():
    data = request.json
    book_id = data["bookId"]
    member_id = data["memberId"]
    duration_days = int(data.get("durationDays", 7))

    book = next((b for b in db_manager.books if b.item_id == book_id), None)
    member = next((m for m in db_manager.members if m.member_id == member_id), None)

    if not book or not member:
        return jsonify({"error": "Buku atau Anggota tidak ditemukan"}), 404

    if book.available_copies <= 0:
        return jsonify({"error": "Stok eksemplar buku saat ini kosong"}), 400

    borrow_date = datetime.now()
    due_date = borrow_date + timedelta(days=duration_days)

    new_id = f"L{len(db_manager.loans) + 1:03d}"
    while any(l.loan_id == new_id for l in db_manager.loans):
        import random
        new_id = f"L{random.randint(100, 999)}"

    new_loan = Loan(
        new_id,
        book_id,
        book.title,
        member_id,
        member.name,
        borrow_date.strftime("%Y-%m-%d"),
        due_date.strftime("%Y-%m-%d"),
        "Dipinjam",
        0
    )

    book.available_copies -= 1
    db_manager.loans.append(new_loan)
    db_manager.save()
    return jsonify(new_loan.to_dict()), 201

@app.route("/api/loans/<loan_id>/return", methods=["POST"])
def return_loan(loan_id):
    loan = next((l for l in db_manager.loans if l.loan_id == loan_id), None)
    if not loan:
        return jsonify({"error": "Transaksi sirkulasi tidak ditemukan"}), 404

    if loan.status == "Kembali":
        return jsonify({"error": "Buku untuk transaksi ini sudah dikembalikan"}), 400

    book = next((b for b in db_manager.books if b.item_id == loan.book_id), None)
    if book:
        book.available_copies = min(book.total_copies, book.available_copies + 1)

    # Hitung denda keterlambatan final
    fine = 0
    try:
        due = datetime.strptime(loan.due_date, "%Y-%m-%d").date()
        today = datetime.now().date()
        if today > due:
            fine = (today - due).days * 2000
    except Exception:
        pass

    loan.status = "Kembali"
    loan.fine_amount = fine
    db_manager.save()
    return jsonify(loan.to_dict())


if __name__ == "__main__":
    print(f"Server REST API PustakaKita aktif berjalan di port {PORT}")
    app.run(host="0.0.0.0", port=PORT)