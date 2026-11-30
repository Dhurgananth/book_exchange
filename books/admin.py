from django.contrib import admin
from .models import Book, BookRequest, Profile

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'isbn', 'edition', 'copy_count', 'availability', 'owner')
    search_fields = ('title', 'author', 'isbn')
    list_filter = ('availability',)

@admin.register(BookRequest)
class BookRequestAdmin(admin.ModelAdmin):
    list_display = ('book', 'requester', 'request_type', 'created_at')
    list_filter = ('request_type',)

admin.site.register(Profile)
