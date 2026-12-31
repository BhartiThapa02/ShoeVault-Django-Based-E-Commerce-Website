from decimal import Decimal

from django import template

register = template.Library()


@register.filter
def inr(value):
    """Format rupees the Indian way: 155000 becomes ₹1,55,000."""
    amount = Decimal(value or 0).quantize(Decimal('0.01'))
    whole, paise = f'{abs(amount):.2f}'.split('.')
    head, tail = whole[:-3], whole[-3:]
    groups = []
    while head:
        groups.insert(0, head[-2:])
        head = head[:-2]
    text = ','.join(groups + [tail])
    if paise != '00':
        text += '.' + paise
    return f'{"-" if amount < 0 else ""}₹{text}'


@register.simple_tag(takes_context=True)
def query_with(context, **changes):
    """The current page's query string with some values changed; None removes one."""
    params = context['request'].GET.copy()
    params.pop('page', None)
    for key, value in changes.items():
        params.pop(key, None)
        if value not in (None, ''):
            params[key] = value
    return '?' + params.urlencode()
