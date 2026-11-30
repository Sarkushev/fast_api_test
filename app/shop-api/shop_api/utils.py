def calculate_discount(price, discount_percentage):
    """Calculate the discounted price given the original price and discount percentage."""
    if price < 0 or discount_percentage < 0:
        raise ValueError("Price and discount percentage must be non-negative.")
    discount_amount = price * (discount_percentage / 100)
    return price - discount_amount

def format_price(price):
    """Format the price to two decimal places."""
    return f"${price:.2f}"

def validate_item_data(item_data):
    """Validate the item data for creating or updating a product."""
    required_fields = ['name', 'price', 'quantity']
    for field in required_fields:
        if field not in item_data:
            raise ValueError(f"Missing required field: {field}")
    if item_data['price'] < 0 or item_data['quantity'] < 0:
        raise ValueError("Price and quantity must be non-negative.")