
import re

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError

from PIL import Image, UnidentifiedImageError

from .models import Book, BookRequest, Profile


User = get_user_model()

MAX_IMAGE_SIZE = 2 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    "jpg": "JPEG",
    "jpeg": "JPEG",
    "png": "PNG",
    "webp": "WEBP",
}


# --------------------------------------------------
# ISBN VALIDATION
# --------------------------------------------------

def validate_isbn(value):

    raw = value.replace("-", "").replace(" ", "").upper()

    # ISBN-10 VALIDATION
    if len(raw) == 10:

        if not re.fullmatch(r"\d{9}[\dX]", raw):
            raise ValidationError(
                "ISBN-10 must contain 9 digits followed by a digit or X."
            )

        total = sum(
            (10 - i) * (10 if ch == "X" else int(ch))
            for i, ch in enumerate(raw)
        )

        if total % 11 != 0:
            raise ValidationError("ISBN-10 checksum is invalid.")

    # ISBN-13 VALIDATION
    elif len(raw) == 13:

        if not raw.isdigit():
            raise ValidationError(
                "ISBN-13 must contain only digits."
            )

        total = sum(
            int(ch) * (1 if i % 2 == 0 else 3)
            for i, ch in enumerate(raw[:12])
        )

        check_digit = (10 - total % 10) % 10

        if check_digit != int(raw[-1]):
            raise ValidationError(
                "ISBN-13 checksum is invalid."
            )

    else:

        raise ValidationError(
            "Enter a valid ISBN-10 or ISBN-13."
        )


# --------------------------------------------------
# IMAGE VALIDATION
# --------------------------------------------------

def validate_avatar(image):

    if not image:
        return image

    extension = image.name.rsplit(".", 1)[-1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValidationError(
            "Only JPG, JPEG, PNG and WEBP images are allowed."
        )

    if image.size > MAX_IMAGE_SIZE:
        raise ValidationError(
            "Avatar must be 2 MB or smaller."
        )

    try:

        image.seek(0)

        with Image.open(image) as img:

            expected_format = ALLOWED_EXTENSIONS[extension]

            if img.format != expected_format:
                raise ValidationError(
                    "Image content does not match its file extension."
                )

            img.verify()

        image.seek(0)

    except ValidationError:
        raise

    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        Image.DecompressionBombError
    ):
        raise ValidationError(
            "Please upload a valid image file."
        )

    return image


# --------------------------------------------------
# SIGNUP FORM
# --------------------------------------------------

class SignUpForm(UserCreationForm):

    email = forms.EmailField(required=True)

    avatar = forms.ImageField(
        required=False,
        help_text="JPG, JPEG, PNG or WEBP; maximum 2 MB."
    )

    class Meta:

        model = User

        fields = (
            "username",
            "email",
            "password1",
            "password2"
        )

    def clean_email(self):

        email = self.cleaned_data["email"].strip()

        if User.objects.filter(
            email__iexact=email
        ).exists():

            raise ValidationError(
                "This email address is already registered."
            )

        return email

    def clean_avatar(self):

        image = self.cleaned_data.get("avatar")

        return validate_avatar(image)


# --------------------------------------------------
# PROFILE FORM
# --------------------------------------------------

class ProfileForm(forms.ModelForm):

    class Meta:

        model = Profile

        fields = ("avatar",)

    def clean_avatar(self):

        image = self.cleaned_data.get("avatar")

        return validate_avatar(image)


# --------------------------------------------------
# BOOK FORM
# --------------------------------------------------

class BookForm(forms.ModelForm):

    isbn = forms.CharField(
        max_length=17,
        validators=[validate_isbn],
        help_text="Enter a valid ISBN-10 or ISBN-13."
    )

    class Meta:

        model = Book

        fields = (
            "title",
            "author",
            "isbn",
            "edition",
            "copy_count",
            "availability",
            "description"
        )

        widgets = {
            "description": forms.Textarea(
                attrs={"rows": 4}
            )
        }

    def clean_title(self):

        value = self.cleaned_data["title"].strip()

        if not value:
            raise ValidationError(
                "Book title is required."
            )

        return value

    def clean_author(self):

        value = self.cleaned_data["author"].strip()

        if not value:
            raise ValidationError(
                "Author name is required."
            )

        return value

    def clean_isbn(self):

        value = self.cleaned_data["isbn"]

        # Normalize ISBN before saving
        value = value.replace("-", "").replace(" ", "").upper()

        return value

    def clean_edition(self):

        edition = self.cleaned_data["edition"]

        if not 1 <= edition <= 100:
            raise ValidationError(
                "Edition must be between 1 and 100."
            )

        return edition

    def clean_copy_count(self):

        count = self.cleaned_data["copy_count"]

        if not 1 <= count <= 100:
            raise ValidationError(
                "Copy count must be between 1 and 100."
            )

        return count


# --------------------------------------------------
# BOOK REQUEST FORM
# --------------------------------------------------

class BookRequestForm(forms.ModelForm):

    class Meta:

        model = BookRequest

        fields = (
            "request_type",
            "message"
        )

        widgets = {
            "message": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Explain your request..."
                }
            )
        }

    def clean_message(self):

        message = self.cleaned_data["message"].strip()

        if len(message) < 10:
            raise ValidationError(
                "Please enter at least 10 characters."
            )

        if len(message) > 1000:
            raise ValidationError(
                "Message cannot exceed 1000 characters."
            )

        return message
