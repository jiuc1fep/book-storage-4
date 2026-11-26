from django import forms
from datetime import date
from .models import Book


class BookForm(forms.Form):
    title = forms.CharField(
        label='Название книги',
        max_length=100
    )

    author = forms.CharField(
        label='Автор',
        max_length=100
    )

    year = forms.IntegerField(
        label='Год издания',
        min_value=1450,
        max_value=date.today().year
    )

    pages = forms.IntegerField(
        label='Количество страниц',
        min_value=1
    )

    file_format = forms.ChoiceField(
        label='Способ сохранения',
        choices=[
            ('json', 'JSON'),
            ('xml', 'XML'),
            ('db', 'База данных SQLite')
        ]
    )


class UploadFileForm(forms.Form):
    file = forms.FileField(
        label='Выберите JSON или XML файл'
    )


class BookModelForm(forms.ModelForm):

    class Meta:
        model = Book

        fields = [
            "title",
            "author",
            "year",
            "pages"
        ]

        labels = {
            "title": "Название книги",
            "author": "Автор",
            "year": "Год издания",
            "pages": "Количество страниц"
        }

        widgets = {
            "title": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "author": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "year": forms.NumberInput(
                attrs={"class": "form-control"}
            ),
            "pages": forms.NumberInput(
                attrs={"class": "form-control"}
            )
        }

    def clean_year(self):

        year = self.cleaned_data["year"]

        if year < 1450 or year > date.today().year:
            raise forms.ValidationError(
                "Укажите корректный год издания."
            )

        return year
