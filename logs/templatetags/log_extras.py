from django import template

register = template.Library()

@register.filter(name='filter_type')
def filter_type(queryset, r_type):
    return queryset.filter(reaction_type=r_type)
