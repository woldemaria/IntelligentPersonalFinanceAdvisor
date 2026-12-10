
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Union


NumericValue = Union[int, float, str, Decimal]


DEFAULT_CURRENCY = "ETB"

CURRENCY_SYMBOLS = {
    "ETB": "Br",
    "USD": "$",
    "EUR": "€",
    "GBP": "£",
    "KES": "KSh",
    "INR": "₹",
}


def to_decimal(value: NumericValue) -> Decimal:
    """Convert a numeric value into Decimal safely."""

    if isinstance(value, bool):
        raise ValueError("Boolean values are not valid monetary amounts.")

    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValueError("Invalid monetary amount.") from exc

    if not amount.is_finite():
        raise ValueError("Monetary amount must be finite.")

    return amount


def validate_amount(
    amount: NumericValue,
    allow_zero: bool = True,
) -> Decimal:
    """Validate a monetary amount."""

    value = to_decimal(amount)

    if value < 0:
        raise ValueError("Amount cannot be negative.")

    if not allow_zero and value == 0:
        raise ValueError("Amount must be greater than zero.")

    return value


def round_currency(
    amount: NumericValue,
    decimal_places: int = 2,
) -> Decimal:
    """Round a monetary amount using financial rounding."""

    if decimal_places < 0 or decimal_places > 6:
        raise ValueError("Decimal places must be between 0 and 6.")

    value = to_decimal(amount)

    quantizer = Decimal("1").scaleb(-decimal_places)

    return value.quantize(
        quantizer,
        rounding=ROUND_HALF_UP,
    )


def format_currency(
    amount: NumericValue,
    currency: str = DEFAULT_CURRENCY,
    decimal_places: int = 2,
) -> str:
    """Format a monetary amount with its currency symbol."""

    value = round_currency(amount, decimal_places)

    currency_code = currency.upper().strip()

    symbol = CURRENCY_SYMBOLS.get(
        currency_code,
        currency_code,
    )

    formatted_amount = f"{value:,.{decimal_places}f}"

    return f"{symbol} {formatted_amount}"


def add_amounts(*amounts: NumericValue) -> Decimal:
    """Calculate the sum of monetary amounts."""

    return sum(
        (to_decimal(amount) for amount in amounts),
        Decimal("0"),
    )


def subtract_amounts(
    first_amount: NumericValue,
    second_amount: NumericValue,
) -> Decimal:
    """Subtract one monetary amount from another."""

    return (
        to_decimal(first_amount)
        - to_decimal(second_amount)
    )


def calculate_percentage(
    part: NumericValue,
    total: NumericValue,
    decimal_places: int = 2,
) -> Decimal:
    """Calculate a percentage safely."""

    total_value = to_decimal(total)

    if total_value == 0:
        return Decimal("0").quantize(
            Decimal("1").scaleb(-decimal_places)
        )

    percentage = (
        to_decimal(part) / total_value
    ) * Decimal("100")

    return round_currency(
        percentage,
        decimal_places,
    )


def convert_currency(
    amount: NumericValue,
    exchange_rate: NumericValue,
    decimal_places: int = 2,
) -> Decimal:
    """Convert currency using a supplied exchange rate."""

    amount_value = validate_amount(amount)

    rate_value = validate_amount(
        exchange_rate,
        allow_zero=False,
    )

    converted_amount = amount_value * rate_value

    return round_currency(
        converted_amount,
        decimal_places,
    )
