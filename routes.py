from flask import Blueprint, render_template, request, redirect, url_for, jsonify
from models import Book
from extensions import db

main = Blueprint("main", __name__)

# ------------------------
# HTML Routes
# ------------------------
@main.route("/")
def index():
    books = Book.query.order_by(Book.published_year).all()
    return render_template("index.html", books=books)

@main.route("/add", methods=["GET", "POST"])
def add_book():
    if request.method == "POST":
        title = request.form["title"]
        author = request.form["author"]
        quantity = int(request.form["quantity"])
        published_year = int(request.form["published_year"])
        book = Book(title=title, author=author, quantity=quantity, published_year=published_year)
        db.session.add(book)
        db.session.commit()
        return redirect(url_for("main.index"))
    return render_template("add_book.html")

@main.route("/update/<int:id>", methods=["GET", "POST"])
def update_book(id):
    book = Book.query.get_or_404(id)
    if request.method == "POST":
        book.quantity = int(request.form["quantity"])
        db.session.commit()
        return redirect(url_for("main.index"))
    return render_template("update_book.html", book=book)

@main.route("/delete/<int:id>")
def delete_book(id):
    book = Book.query.get_or_404(id)
    db.session.delete(book)
    db.session.commit()
    return redirect(url_for("main.index"))

# ------------------------
# API Routes for Postman
# ------------------------
@main.route("/api/books", methods=["GET"])
def api_get_books():
    books = Book.query.order_by(Book.published_year).all()
    return jsonify([{
        "id": b.id,
        "title": b.title,
        "author": b.author,
        "quantity": b.quantity,
        "published_year": b.published_year
    } for b in books])

@main.route("/api/books", methods=["POST"])
def api_add_book():
    data = request.get_json()
    book = Book(
        title=data["title"],
        author=data["author"],
        quantity=int(data.get("quantity", 0)),
        published_year=int(data["published_year"])
    )
    db.session.add(book)
    db.session.commit()
    return jsonify({
        "id": book.id,
        "title": book.title,
        "author": book.author,
        "quantity": book.quantity,
        "published_year": book.published_year
    }), 201

@main.route("/api/books/<int:id>", methods=["PUT"])
def api_update_book(id):
    book = Book.query.get_or_404(id)
    data = request.get_json()
    if "quantity" in data:
        book.quantity = int(data["quantity"])
    db.session.commit()
    return jsonify({
        "id": book.id,
        "title": book.title,
        "author": book.author,
        "quantity": book.quantity,
        "published_year": book.published_year
    })

@main.route("/api/books/<int:id>", methods=["DELETE"])
def api_delete_book(id):
    book = Book.query.get_or_404(id)
    db.session.delete(book)
    db.session.commit()
    return jsonify({"message": f"Book {id} deleted successfully."})
