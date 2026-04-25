from __future__ import annotations

from django import template

register = template.Library()


@register.filter
def get_attr(obj, attr_name):
    if obj is None:
        return ''
    value = obj
    for part in attr_name.split('.'):
        value = getattr(value, part, '')
        if callable(value):
            value = value()
    return value


@register.filter
def multiply(value, arg):
    try:
        return value * arg
    except Exception:
        return ''
