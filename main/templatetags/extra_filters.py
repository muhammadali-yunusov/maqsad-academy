from django import template

register = template.Library()


@register.filter
def letter(value):
    try:
        return chr(int(value) + 64)
    except (ValueError, TypeError):
        return value


@register.filter
def subtract(value, arg):
    try:
        return int(value) - int(arg)
    except (ValueError, TypeError):
        return 0


@register.filter
def multiply(value, arg):
    try:
        return int(value) * int(arg)
    except (ValueError, TypeError):
        return 0


@register.filter
def divide(value, arg):
    try:
        return round(int(value) / int(arg))
    except (ValueError, TypeError, ZeroDivisionError):
        return 0


@register.filter
def percent_of(value, arg):
    try:
        return round(int(value) / int(arg) * 100)
    except (ValueError, TypeError, ZeroDivisionError):
        return 0
