from django import template

register = template.Library()

@register.filter
def filter_type(queryset, r_type):
    return [r for r in queryset if r.reaction_type == r_type]
