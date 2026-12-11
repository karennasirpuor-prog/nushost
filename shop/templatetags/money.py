from django import template

register = template.Library()

_PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


@register.filter
def money_bilingual(value, currency="Toman"):
    """Render an integer amount in Persian and Western digits."""
    try:
        amount = int(value or 0)
    except (TypeError, ValueError):
        return value
    western = f"{amount:,}"
    persian = western.translate(_PERSIAN_DIGITS).replace(",", "٬")
    currency_fa = "تومان" if currency.lower() in ("toman", "تومان") else currency
    return f"{persian} {currency_fa} | {western} {currency}"
