
from django.db import models


class Book(models.Model):
    title = models.CharField(
        max_length=200,
        verbose_name="Название книги"
    )

    author = models.CharField(
        max_length=150,
        verbose_name="Автор"
    )

    year = models.PositiveIntegerField(
        verbose_name="Год издания"
    )

    pages = models.PositiveIntegerField(
        verbose_name="Количество страниц"
    )

    def __str__(self):
        return f"{self.title} — {self.author}"

    class Meta:
        verbose_name = "Книга"
        verbose_name_plural = "Книги"
        constraints = [
            models.UniqueConstraint(
                fields=["title", "author", "year", "pages"],
                name="unique_book"
            )
        ]
