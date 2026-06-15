from django.shortcuts import render , redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib.auth import authenticate, login, logout
from django.utils.http import url_has_allowed_host_and_scheme
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib import messages
from django.http import JsonResponse
from django.contrib.auth.models import User
from django.db import IntegrityError
from django.conf import settings
from django.db.models import Q


from .models import Book, Favorite , Category

# --------- علاقه مندی  ----------
def favorites(request):
    if request.user.is_authenticated:
        ids = set(
            Favorite.objects.filter(user=request.user)
            .values_list("book_id", flat=True)      #فقط مقدار فیلد خارجی book_id رو می‌گیره
        )
        return {"favorite_ids": ids}
    return {"favorite_ids": set()}

# --------- ابزار کمکی بازگشت به صفحه قبل/next ----------
def _redirect_back(request, fallback_name="website:home"):
    # POST[next] -> GET[next] -> HTTP_REFERER -> fallback
    next_url = request.POST.get("next") or request.GET.get("next")
    if next_url and url_has_allowed_host_and_scheme(next_url,
                                                    allowed_hosts={request.get_host()}):
        return redirect(next_url)
    referer = request.META.get("HTTP_REFERER")
    if referer and url_has_allowed_host_and_scheme(referer,
                                                   allowed_hosts={request.get_host()}):
        return redirect(referer)
    return redirect(fallback_name)

# --- Pagination: 6 آیتم در هر صفحه ---
def paginate(request, queryset, per_page=6):
    paginator = Paginator(queryset, per_page)
    page_number = request.GET.get("page")
    try:
        page_obj = paginator.page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    qs = request.GET.copy()
    qs.pop("page", None)        # پارامتر page رو حذف می‌کنه
    base_query = qs.urlencode()     # encoding other querystring 
    return page_obj, paginator, base_query


# ------------------ صفحه اصلی ------------------
def library(request):
    books = Book.objects.filter(status=1)
    
        # جستجو
    q = (request.GET.get("q") or "").strip()
    if q:
        books = books.filter(
            Q(title__icontains=q) |
            Q(summary__icontains=q) |      
            Q(author__icontains=q) |
            Q(shabak__icontains=q)         
        ).distinct()
        
        # فیلتر دسته بندی 
    cat = (request.GET.get("cat") or "").strip()
    if cat:
        if cat.isdigit():
            books = books.filter(categories__id=int(cat))
        else:
            books = books.filter(
                Q(categories__slug=cat) | Q(categories__name__iexact=cat)
            )
        books = books.distinct()
        
        # فیلتر نویسنده
    author = (request.GET.get("author") or "").strip()
    if author:
        books = books.filter(author__iexact=author)
        
        # فیلتر «فقط علاقه‌مندی‌ها» (برای کاربر لاگین)
    show_only_favorites = request.user.is_authenticated and request.GET.get("fav") == "1"
    if show_only_favorites:
        books = books.filter(favorited_by__user=request.user).distinct()
         
        # اضافه کردن تمام ابجکت های کتگوری به متغیر
    categories = Category.objects.all().order_by("name")
    
        # اضافه کردن لیست نویسنده ها از روی کتاب های فعال
    authors = (Book.objects.filter(status=1)
               .values_list("author", flat=True)
               .distinct().order_by("author"))
    
        #  پیجینیت کردن صفحه با 6 ابجکت در هر صفحه
    page_obj, paginator, base_query = paginate(request, books, per_page=6)
    
    context = {
        "page_obj": page_obj,
        "paginator": paginator,
        "is_paginated": page_obj.has_other_pages(),
        "base_query": base_query,
        "show_only_favorites": show_only_favorites,
        "q": q,
        "active_cat": cat,
        "categories": categories,
        "authors": authors,
    }
    return render(request, "library.html", context)


# ------------------ صفحه اطلاعات یک کتاب ------------------
def book_detail(request, title):
    book = get_object_or_404(
        Book.objects.prefetch_related('categories'), 
        title=title
    )
    
     # اضافه کردن تمام ابجکت های کتگوری به متغیر
    categories = Category.objects.all().order_by("name")
    
    # اضافه کردن لیست نویسنده ها از روی کتاب های فعال
    authors = (Book.objects.filter(status=1)
               .values_list("author", flat=True)
               .distinct().order_by("author"))
    
    
    context = {"book": book,
               "categories": categories,
               "authors": authors,
               }
    
    return render(request, 'book.html', context)

# ------------------ صفحه تمام کتاب ها ------------------
def all_books(request):
    books = Book.objects.filter(status=1)
    
     # اضافه کردن تمام ابجکت های کتگوری به متغیر
    categories = Category.objects.all().order_by("name")
    
    # اضافه کردن لیست نویسنده ها از روی کتاب های فعال
    authors = (Book.objects.filter(status=1)
               .values_list("author", flat=True)
               .distinct().order_by("author"))
    
    #  پیجینیت کردن صفحه با 6 ابجکت در هر صفحه
    page_obj, paginator, base_query = paginate(request, books, per_page=6)
    
    context = {
        "page_obj": page_obj,
        "paginator": paginator,
        "is_paginated": page_obj.has_other_pages(),
        "base_query": base_query,
        "categories": categories,
        "authors": authors,
        }
    
    return render(request, 'all_books.html', context)


# ------------------ Auth سراسری ------------------
@require_POST
def login_view(request):
    username = request.POST.get("username", "").strip()
    password = request.POST.get("password", "")

    if not username or not password:
        messages.error(request, "نام کاربری و رمز عبور الزامی است.", extra_tags="login")
        return _redirect_back(request)

    user = authenticate(request, username=username, password=password)
    if user is None:
        messages.error(request, "نام کاربری یا رمز عبور نادرست است.", extra_tags="login")
        return _redirect_back(request)

    login(request, user)
    messages.success(request, "با موفقیت وارد شدید.", extra_tags="login")
    return _redirect_back(request)


@require_POST
def register_view(request):
    username = request.POST.get("username", "").strip()
    password = request.POST.get("password", "")

    if not username or not password:
        messages.error(request, "نام کاربری و رمز عبور الزامی است.", extra_tags="register")
        return _redirect_back(request)

    try:
        User.objects.create_user(username=username, password=password)
        messages.success(request, "ثبت‌نام با موفقیت انجام شد. حالا می‌توانید وارد شوید.", extra_tags="register")
    except IntegrityError:
        messages.error(request, "این نام کاربری قبلاً ثبت شده است.", extra_tags="register")
    except Exception:
        messages.error(request, "خطایی رخ داد. دوباره تلاش کنید.", extra_tags="register")

    return _redirect_back(request)


def logout_view(request):
    logout(request)
    messages.info(request, "خروج انجام شد.")
    return _redirect_back(request)


# ------------------ علاقه‌مندی‌ها ------------------
@login_required
@require_POST
def toggle_favorite(request, pk):
    book = get_object_or_404(Book, pk=pk)
    fav, created = Favorite.objects.get_or_create(user=request.user, book=book)
    if not created:
        fav.delete()
        favorited = False
    else:
        favorited = True

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"ok": True, "favorited": favorited})

    return _redirect_back(request)
