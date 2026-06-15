from django import template
from django.utils.text import slugify

register = template.Library()

@register.filter
def slug_fa(value):
    # اسلاگ یونیکد: فاصله‌ها -> - ، کاراکترهای فارسی حفظ میشن
    return slugify(value, allow_unicode=True)
