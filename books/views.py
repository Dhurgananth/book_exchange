
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import (
    BookForm,
    BookRequestForm,
    ProfileForm,
    SignUpForm,
)

from .models import Book, BookRequest, Profile


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

def home(request):

    latest_books = Book.objects.select_related(
        "owner"
    ).order_by("-created_at")[:6]

    return render(
        request,
        "home.html",
        {
            "latest_books": latest_books
        }
    )


# --------------------------------------------------
# USER SIGNUP
# --------------------------------------------------

def signup_view(request):

    if request.user.is_authenticated:
        return redirect("book_list")

    if request.method == "POST":

        form = SignUpForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            try:
                with transaction.atomic():

                    user = form.save()

                    Profile.objects.get_or_create(
                        user=user,
                        defaults={
                            "avatar": form.cleaned_data.get("avatar")
                        }
                    )

                login(request, user)

                messages.success(
                    request,
                    "Your account has been created successfully."
                )

                return redirect("book_list")

            except IntegrityError:

                messages.error(
                    request,
                    "Unable to create account. Please try again."
                )

    else:

        form = SignUpForm()

    return render(
        request,
        "signup.html",
        {
            "form": form
        }
    )


# --------------------------------------------------
# BOOK LIST + SEARCH + PAGINATION
# --------------------------------------------------

def book_list(request):

    books = Book.objects.select_related(
        "owner"
    ).order_by("-created_at")

    query = request.GET.get("q", "").strip()

    if query:

        books = books.filter(
            Q(title__icontains=query) |
            Q(author__icontains=query) |
            Q(isbn__icontains=query)
        )

    paginator = Paginator(books, 5)

    page_obj = paginator.get_page(
        request.GET.get("page")
    )

    return render(
        request,
        "book_list.html",
        {
            "page_obj": page_obj,
            "query": query,
        }
    )


# --------------------------------------------------
# BOOK DETAILS
# --------------------------------------------------

def book_detail(request, pk):

    book = get_object_or_404(
        Book.objects.select_related("owner"),
        pk=pk
    )

    return render(
        request,
        "book_detail.html",
        {
            "book": book
        }
    )


# --------------------------------------------------
# CREATE BOOK
# --------------------------------------------------

@login_required
def book_create(request):

    if request.method == "POST":

        form = BookForm(request.POST)

        if form.is_valid():

            try:

                book = form.save(commit=False)

                book.owner = request.user

                book.save()

                messages.success(
                    request,
                    "Book listing created successfully."
                )

                return redirect(
                    "book_detail",
                    pk=book.pk
                )

            except IntegrityError:

                form.add_error(
                    "isbn",
                    "This ISBN is already registered."
                )

    else:

        form = BookForm()

    return render(
        request,
        "book_form.html",
        {
            "form": form,
            "page_title": "Add a Book"
        }
    )


# --------------------------------------------------
# UPDATE BOOK
# --------------------------------------------------

@login_required
def book_update(request, pk):

    book = get_object_or_404(
        Book,
        pk=pk
    )

    # OWNER PERMISSION CHECK
    if book.owner_id != request.user.id:

        messages.error(
            request,
            "Only the listing owner can edit this book."
        )

        return redirect(
            "book_detail",
            pk=book.pk
        )

    if request.method == "POST":

        form = BookForm(
            request.POST,
            instance=book
        )

        if form.is_valid():

            try:

                form.save()

                messages.success(
                    request,
                    "Book listing updated successfully."
                )

                return redirect(
                    "book_detail",
                    pk=book.pk
                )

            except IntegrityError:

                form.add_error(
                    "isbn",
                    "This ISBN is already registered."
                )

    else:

        form = BookForm(
            instance=book
        )

    return render(
        request,
        "book_form.html",
        {
            "form": form,
            "page_title": "Edit Book"
        }
    )


# --------------------------------------------------
# DELETE BOOK
# --------------------------------------------------

@login_required
def book_delete(request, pk):

    book = get_object_or_404(
        Book,
        pk=pk
    )

    # OWNER PERMISSION CHECK
    if book.owner_id != request.user.id:

        messages.error(
            request,
            "Only the listing owner can delete this book."
        )

        return redirect(
            "book_detail",
            pk=book.pk
        )

    if request.method == "POST":

        book.delete()

        messages.success(
            request,
            "Book listing deleted successfully."
        )

        return redirect("book_list")

    return render(
        request,
        "book_confirm_delete.html",
        {
            "book": book
        }
    )


# --------------------------------------------------
# BORROW / SWAP / INQUIRY REQUEST
# --------------------------------------------------

@login_required
def request_book(request, pk):

    book = get_object_or_404(
        Book,
        pk=pk
    )

    # PREVENT REQUESTING OWN BOOK
    if book.owner_id == request.user.id:

        messages.info(
            request,
            "You cannot send a request for your own listing."
        )

        return redirect(
            "book_detail",
            pk=book.pk
        )

    # PREVENT REQUEST FOR BORROWED BOOK
    if book.availability == Book.Availability.BORROWED:

        messages.error(
            request,
            "This book is currently borrowed and unavailable."
        )

        return redirect(
            "book_detail",
            pk=book.pk
        )

    if request.method == "POST":

        form = BookRequestForm(request.POST)

        if form.is_valid():

            book_request = form.save(commit=False)

            book_request.book = book

            book_request.requester = request.user

            book_request.save()

            messages.success(
                request,
                "Your request has been submitted successfully."
            )

            return redirect(
                "book_detail",
                pk=book.pk
            )

    else:

        form = BookRequestForm()

    return render(
        request,
        "request_form.html",
        {
            "form": form,
            "book": book
        }
    )


# --------------------------------------------------
# OWNER'S RECEIVED REQUESTS
# --------------------------------------------------

@login_required
def my_requests(request):

    requests = BookRequest.objects.filter(
        book__owner=request.user
    ).select_related(
        "book",
        "requester"
    ).order_by("-created_at")

    return render(
        request,
        "my_requests.html",
        {
            "requests": requests
        }
    )


# --------------------------------------------------
# PROFILE VIEW + AVATAR UPDATE
# --------------------------------------------------

@login_required
def profile_view(request):

    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == "POST":

        form = ProfileForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Profile photo updated successfully."
            )

            return redirect("profile")

    else:

        form = ProfileForm(
            instance=profile
        )

    return render(
        request,
        "profile.html",
        {
            "form": form,
            "profile": profile
        }
    )
