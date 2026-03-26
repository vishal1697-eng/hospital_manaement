from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class UserRegisterForm(UserCreationForm):

    email = forms.EmailField()

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'role',
            'password1',
            'password2'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.Select):
                base_class = "form-select"
            else:
                base_class = "form-control"

            field.widget.attrs.setdefault("class", base_class)

            if name in {"password1", "password2"}:
                field.widget.attrs.setdefault("autocomplete", "new-password")
