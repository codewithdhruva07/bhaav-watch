
def generate_negotiation_suggestion(analysis: dict) -> dict:
    """Generate a simple, explainable negotiation suggestion."""

    verdict = analysis["verdict"]
    difference = analysis["difference"]
    reference_price = analysis["reference_price"]

    if verdict == "Insufficient data":
        return {
            "suggestion": "No reliable market reference is available. "
                          "Check prices from other suppliers.",
            "target_price": None
        }

    if verdict == "Above reference price":
        target_price = round(reference_price, 2)

        return {
            "suggestion": (
                f"The purchase price is ₹{difference:.2f} "
                "above the reference price per unit. "
                f"Try negotiating toward ₹{target_price:.2f} per unit."
            ),
            "target_price": target_price
        }

    if verdict == "Below reference price":
        return {
            "suggestion": (
                "Your purchase price is below the reference price. "
                "This appears to be a good purchase."
            ),
            "target_price": None
        }

    return {
        "suggestion": (
            "Your purchase price is within the reference range. "
            "You can ask the supplier for a small discount "
            "or better payment terms."
        ),
        "target_price": None
    }

def get_negotiation_phrase(language: str, target_price=None) -> str:
    """Return a simple negotiation phrase in the selected language."""

    if target_price is None:
        phrases = {
            "english": "Could you please offer a better price?",
            "kannada": "ದಯವಿಟ್ಟು ಸ್ವಲ್ಪ ಕಡಿಮೆ ಬೆಲೆ ನೀಡಬಹುದೇ?",
            "hindi": "क्या आप थोड़ा कम दाम दे सकते हैं?"
        }
    else:
        phrases = {
            "english": (
                f"Could you offer this at ₹{target_price:.2f} "
                "per unit?"
            ),
            "kannada": (
                f"ಈ ವಸ್ತುವನ್ನು ಪ್ರತಿ ಯೂನಿಟ್‌ಗೆ "
                f"₹{target_price:.2f} ದರದಲ್ಲಿ ನೀಡಬಹುದೇ?"
            ),
            "hindi": (
                f"क्या आप यह सामान ₹{target_price:.2f} "
                "प्रति यूनिट दे सकते हैं?"
            )
        }

    return phrases.get(
        language.lower(),
        phrases["english"]
    )
