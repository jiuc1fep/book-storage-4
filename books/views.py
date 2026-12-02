from pathlib import Path
import uuid

from django.conf import settings
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.db.models import Q

from .models import Book
from .forms import BookModelForm
from .forms import BookForm, UploadFileForm
from .utils import (
    save_book,
    read_book,
    get_books_folder
)


# Страница добавления книги

def add_book(request):

    if request.method == "POST":

        form = BookForm(request.POST)

        if form.is_valid():

            book = {
                "title": form.cleaned_data["title"],
                "author": form.cleaned_data["author"],
                "year": form.cleaned_data["year"],
                "pages": form.cleaned_data["pages"]
            }

            storage = form.cleaned_data['file_format']

            if storage == "db":

                # Проверяем наличие такой книги
                exists = Book.objects.filter(
                    title=book["title"],
                    author=book["author"],
                    year=book["year"],
                    pages=book["pages"]
                ).exists()

                if exists:
                    messages.warning(
                        request,
                        "Такая книга уже существует в базе данных!"
                    )
                else:
                    Book.objects.create(**book)

                    messages.success(
                        request,
                        "Книга успешно сохранена в SQLite!"
                    )

            else:

                save_book(book, storage)

                messages.success(
                    request,
                    f"Книга сохранена в формате {storage.upper()}!"
                )

            return redirect("book_list")

    else:
        form = BookForm()

    return render(
        request,
        "books/add_book.html",
        {"form": form}
    )


# Страница загрузки файла
def upload_book(request):

    if request.method == 'POST':

        form = UploadFileForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            uploaded_file = form.cleaned_data['file']

            extension = Path(uploaded_file.name).suffix.lower()

            if extension not in ['.json', '.xml']:

                messages.error(
                    request,
                    'Разрешены только JSON и XML файлы'
                )

                return redirect('upload_book')

            # Ограничение размера файла: 1 МБ
            if uploaded_file.size > 1024 * 1024:

                messages.error(
                    request,
                    'Размер файла не должен превышать 1 МБ'
                )

                return redirect('upload_book')

            folder = get_books_folder()

            filename = f'{uuid.uuid4().hex}{extension}'
            filepath = folder / filename

            try:

                # Сохраняем файл частями
                with open(filepath, 'wb') as destination:
                    for chunk in uploaded_file.chunks():
                        destination.write(chunk)

                # Проверяем содержимое
                read_book(filepath)

            except (ValueError, KeyError, TypeError,
                    UnicodeError, OSError,
                    __import__('json').JSONDecodeError,
                    __import__('xml.etree.ElementTree',
                               fromlist=['ParseError']).ParseError) as error:

                # Удаляем невалидный файл
                filepath.unlink(missing_ok=True)

                messages.error(
                    request,
                    f'Ошибка файла: {error}'
                )

                return redirect('upload_book')

            messages.success(
                request,
                'Файл успешно загружен!'
            )

            return redirect('book_list')

    else:
        form = UploadFileForm()

    return render(
        request,
        'books/upload_book.html',
        {'form': form}
    )


# Страница просмотра всех книг

def book_list(request):

    source = request.GET.get("source", "files")

    if source == "db":

        books = Book.objects.all().order_by("title")

    else:

        source = "files"

        folder = get_books_folder()
        books = []

        files = sorted(folder.iterdir())

        for filepath in files:

            if not filepath.is_file():
                continue

            if filepath.suffix.lower() not in [".json", ".xml"]:
                continue

            try:
                book = read_book(filepath)
                book["filename"] = filepath.name
                books.append(book)

            except Exception:
                continue

    return render(
        request,
        "books/book_list.html",
        {
            "books": books,
            "source": source
        }
    )

def search_books(request):

    query = request.GET.get("q", "").strip().casefold()

    books = Book.objects.all()

    results = []

    for book in books:

        title = book.title.casefold()
        author = book.author.casefold()

        # Регистронезависимый поиск
        if query in title or query in author:

            results.append({
                "id": book.id,
                "title": book.title,
                "author": book.author,
                "year": book.year,
                "pages": book.pages
            })

    return JsonResponse({
        "books": results
    })

def edit_book(request, book_id):

    book = get_object_or_404(Book, id=book_id)

    if request.method == "POST":

        form = BookModelForm(
            request.POST,
            instance=book
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Книга успешно изменена!"
            )

            return redirect("/?source=db")

    else:

        form = BookModelForm(instance=book)

    return render(
        request,
        "books/edit_book.html",
        {
            "form": form,
            "book": book
        }
    )

def delete_book(request, book_id):

    if request.method == "POST":

        book = get_object_or_404(Book, id=book_id)

        book.delete()

        messages.success(
            request,
            "Книга успешно удалена!"
        )

    return redirect("/?source=db")

