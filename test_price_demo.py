
from backend.price_engine import (
    calculate_unit_price,
    calculate_price_difference,
    calculate_percentage_difference,
    classify_price
)

print("Unit price:",
      calculate_unit_price(10, 1500))

print("Price difference:",
      calculate_price_difference(150, 130))

print("Percentage difference:",
      calculate_percentage_difference(150, 130))

print("Price verdict:",
      classify_price(150, 130))
from backend.price_engine import get_reference_price

print("Tomato market price:", get_reference_price("tomato"))

from backend.price_engine import analyze_purchase

result = analyze_purchase("tomato", 35)

print("\n--- Purchase Analysis ---")
print("Item:", result["item"])
print("Purchase price:", result["purchase_price"])
print("Market reference:", result["reference_price"])
print("Difference:", result["difference"])
print("Percentage:", result["percentage"], "%")
print("Verdict:", result["verdict"])

from backend.negotiation_engine import generate_negotiation_suggestion

negotiation = generate_negotiation_suggestion(result)

print("\n--- Negotiation Suggestion ---")
print(negotiation["suggestion"])
print("Target price:", negotiation["target_price"])

from backend.negotiation_engine import get_negotiation_phrase

print("\n--- Kannada Negotiation Phrase ---")
print(get_negotiation_phrase("kannada", 30))
