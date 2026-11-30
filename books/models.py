from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)

    def __str__(self):
        return f'{self.user.username} profile'

class Book(models.Model):
    class Availability(models.TextChoices):
        AVAILABLE = 'available', 'Available'
        RESERVED = 'reserved', 'Reserved'
        BORROWED = 'borrowed', 'Borrowed'

    title = models.CharField(max_length=200)
    author = models.CharField(max_length=150)
    isbn = models.CharField(max_length=17, unique=True, help_text='Enter ISBN-10 or ISBN-13, with or without hyphens.')
    edition = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(100)])
    copy_count = models.PositiveSmallIntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(100)])
    availability = models.CharField(max_length=10, choices=Availability.choices, default=Availability.AVAILABLE)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='book_listings')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.title} by {self.author}'

class BookRequest(models.Model):
    class RequestType(models.TextChoices):
        BORROW = 'borrow', 'Borrow'
        SWAP = 'swap', 'Swap'
        INQUIRY = 'inquiry', 'General inquiry'

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='requests')
    requester = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='book_requests')
    request_type = models.CharField(max_length=10, choices=RequestType.choices, default=RequestType.BORROW)
    message = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.get_request_type_display()} – {self.book.title}'
