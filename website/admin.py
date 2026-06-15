from django.contrib import admin
from website.models import Book , Category, Favorite

# Register your models here.

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ('name',)
    ordering = ('name',)
    empty_value_display = '-empty-'
    
@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ("user", "book", "created_at")
    list_filter = ("created_at", "user")
    search_fields = ("user__username", "book__title")
    
    
@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author') # ستون هایی که توی لیست نشونشون میده 
    list_filter = (
        ('created_date', admin.DateFieldListFilter),  # Today / Past 7 days / This month / This year
        'status',
        'categories',
    )

    # دسترسی فیلتر زمانی
    date_hierarchy = 'created_date'

    search_fields = ('title', 'summary')

    # مرتب سازی بر اساس تاریخ ساخت کتاب
    ordering = ('-created_date',)

    empty_value_display = '-empty-'


