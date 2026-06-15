from django.contrib import admin
from django.urls import path
from . import views
from .views import *

app_name = 'website'  # Set the app name for admin site registration

urlpatterns = [
    #path('admin/', admin.site.urls),
    path('', library, name='home'),
    path('book/<str:title>/', book_detail, name='book'),
    path('all_books/', all_books, name='all_books'),
    
    # Auth (سراسری)
    path("auth/login/", login_view, name="login"),
    path("auth/register/", register_view, name="register"),
    path("auth/logout/", logout_view, name="logout"),
    
     # علاقه‌مندی
    path("fav/<int:pk>/toggle/", toggle_favorite, name="toggle_favorite"),
    
]
