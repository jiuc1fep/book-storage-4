
from django.urls import path
from . import views

urlpatterns = [

    path(
        "",
        views.book_list,
        name="book_list"
    ),

    path(
        "add/",
        views.add_book,
        name="add_book"
    ),

    path(
        "upload/",
        views.upload_book,
        name="upload_book"
    ),

    path(
        "search/",
        views.search_books,
        name="search_books"
    ),

    path(
        "edit/<int:book_id>/",
        views.edit_book,
        name="edit_book"
    ),

    path(
        "delete/<int:book_id>/",
        views.delete_book,
        name="delete_book"
    ),

]
