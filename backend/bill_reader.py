
import os
import re
import shutil
from datetime import datetime

import pytesseract
from PIL import (
    Image,
    ImageOps,
    ImageEnhance,
    ImageFilter,
)


# ==========================================================
# TESSERACT CONFIGURATION
# ==========================================================

# Allow an explicit executable path when a deployment needs one.
# Windows keeps the developer's local installation path; Linux containers
# discover the executable installed by the Dockerfile on PATH.
configured_tesseract = os.getenv("TESSERACT_CMD")

if configured_tesseract:
    pytesseract.pytesseract.tesseract_cmd = configured_tesseract
elif os.name == "nt":
    windows_tesseract = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    if os.path.exists(windows_tesseract):
        pytesseract.pytesseract.tesseract_cmd = windows_tesseract
else:
    pytesseract.pytesseract.tesseract_cmd = (
        shutil.which("tesseract") or "tesseract"
    )


# ==========================================================
# 1. IMAGE PREPROCESSING
# ==========================================================

def prepare_bill_images(image_file):
    """
    Generate multiple enhanced versions of the uploaded bill
    to improve OCR recognition.
    """

    image = Image.open(image_file).convert("RGB")

    # Enlarge the image for better character recognition.
    width, height = image.size

    enlarged = image.resize(
        (width * 2, height * 2),
        Image.Resampling.LANCZOS,
    )

    grayscale = ImageOps.grayscale(enlarged)

    # Improve contrast and sharpness.
    enhanced = ImageOps.autocontrast(grayscale)

    enhanced = ImageEnhance.Contrast(enhanced).enhance(2.0)

    enhanced = enhanced.filter(
        ImageFilter.UnsharpMask(
            radius=2,
            percent=180,
            threshold=3,
        )
    )

    # Create a black-and-white threshold version.
    threshold = enhanced.point(
        lambda pixel: 255 if pixel > 160 else 0
    )

    return [
        enlarged,
        enhanced,
        threshold,
    ]


# ==========================================================
# 2. OCR TEXT RECOGNITION
# ==========================================================

def _recognize_best_text(images):
    """
    Try multiple Tesseract page segmentation modes
    and select the strongest text result.
    """

    best_text = ""
    best_score = -1

    page_modes = [6, 4, 11]

    important_words = [
        "supplier",
        "item",
        "product",
        "quantity",
        "qty",
        "total",
        "amount",
        "date",
        "invoice",
        "bill",
        "kg",
        "litre",
        "rupees",
    ]

    for image in images:

        for page_mode in page_modes:

            config = f"--oem 3 --psm {page_mode}"

            try:

                data = pytesseract.image_to_data(
                    image,
                    lang="eng",
                    config=config,
                    output_type=pytesseract.Output.DICT,
                )

                words = [
                    word.strip()
                    for word in data["text"]
                    if word.strip()
                ]

                text = " ".join(words)

                confidence_values = [
                    float(value)
                    for value in data["conf"]
                    if str(value).strip() not in ("-1", "")
                    and float(value) >= 0
                ]

                average_confidence = (
                    sum(confidence_values) / len(confidence_values)
                    if confidence_values else 0
                )

                lowered_text = text.lower()

                keyword_score = sum(
                    1
                    for word in important_words
                    if word in lowered_text
                )

                score = (
                    len(text)
                    + keyword_score * 60
                    + average_confidence * 2
                )

                if score > best_score:

                    best_score = score
                    best_text = text

            except Exception:
                continue

    return best_text.strip()


def extract_text_from_image(image_file) -> str:
    """
    Extract printed English text from a bill image.
    Uses image enhancement and multiple OCR configurations.
    """

    try:

        image_file.seek(0)

        images = prepare_bill_images(image_file)

        extracted_text = _recognize_best_text(images)

        return extracted_text.strip()

    except pytesseract.TesseractNotFoundError as error:

        raise RuntimeError(
            "Tesseract OCR was not found. "
            "Ensure Tesseract is installed and available on PATH, or set TESSERACT_CMD."
        ) from error

    except Exception as error:

        raise RuntimeError(
            f"Unable to process the bill image: {error}"
        ) from error


# ==========================================================
# 3. CLEAN OCR TEXT
# ==========================================================

def clean_bill_text(text: str) -> str:

    if not text:
        return ""

    text = text.replace("\x0c", " ")

    lines = []

    for line in text.splitlines():

        line = re.sub(r"\s+", " ", line).strip()

        if line:
            lines.append(line)

    return "\n".join(lines)


# ==========================================================
# 4. SUPPLIER EXTRACTION
# ==========================================================

def extract_supplier(lines: list) -> str | None:

    ignored = re.compile(
        r"^(purchase\s*bill|invoice|tax\s*invoice|receipt|"
        r"date|bill\s*no|invoice\s*no|gstin|phone|mobile|"
        r"address|customer|description)\b",
        re.IGNORECASE,
    )

    for line in lines:

        if not ignored.search(line):
            return line.strip()

    return None


# ==========================================================
# 5. ITEM EXTRACTION
# ==========================================================

def extract_item(text: str) -> str | None:

    patterns = [
        r"(?:item|items|ite[mn]|ltem|lem|product|description)"
        r"\s*[:=\-]?\s*(.+)",

        r"(?:particulars|goods|material)"
        r"\s*[:=\-]?\s*(.+)",
    ]

    for line in text.splitlines():

        for pattern in patterns:

            match = re.search(
                pattern,
                line,
                re.IGNORECASE,
            )

            if match:

                item = match.group(1).strip()

                item = re.sub(
                    r"\s+(?:qty|quantity|rate|amount)\b.*$",
                    "",
                    item,
                    flags=re.IGNORECASE,
                )

                item = item.strip(" :-=|")

                if item:
                    return item

    return None


# ==========================================================
# 6. QUANTITY AND UNIT EXTRACTION
# ==========================================================

def extract_quantity_and_unit(text: str) -> tuple:

    unit_pattern = (
        r"kilograms?|kgs?|kg|"
        r"grams?|gms?|g|"
        r"litres?|liters?|ltr|l|"
        r"millilitres?|milliliters?|ml|"
        r"packets?|pkts?|pkt|"
        r"pieces?|pcs?|"
        r"boxes?|box|"
        r"dozen|quintals?|"
        r"bags?|bottles?"
    )

    patterns = [
        rf"(?:quantity|qty|qnty)\s*[:=\-]?\s*"
        rf"(\d+(?:\.\d+)?)\s*({unit_pattern})\b",

        rf"\b(\d+(?:\.\d+)?)\s*({unit_pattern})\b",
    ]

    unit_mapping = {
        "kgs": "kg",
        "kilogram": "kg",
        "kilograms": "kg",
        "g": "gram",
        "gm": "gram",
        "gms": "gram",
        "grams": "gram",
        "liter": "litre",
        "liters": "litre",
        "litre": "litre",
        "litres": "litre",
        "ltr": "litre",
        "l": "litre",
        "pkt": "packet",
        "pkts": "packet",
        "packets": "packet",
        "pc": "piece",
        "pcs": "piece",
        "pieces": "piece",
        "boxes": "box",
        "bags": "bag",
        "bottles": "bottle",
        "quintals": "quintal",
    }

    for pattern in patterns:

        match = re.search(
            pattern,
            text,
            re.IGNORECASE,
        )

        if match:

            quantity = float(match.group(1))
            raw_unit = match.group(2).lower()

            return quantity, unit_mapping.get(raw_unit, raw_unit)

    return None, None


# ==========================================================
# 7. TOTAL AMOUNT EXTRACTION
# ==========================================================

def extract_total_amount(text: str) -> float | None:

    amount_pattern = (
        r"(?:grand\s*total|total\s*amount|"
        r"net\s*amount|amount\s*due|"
        r"bill\s*amount|total|amount)"
        r"\s*[:=\-]?\s*"
        r"(?:₹|rs\.?|inr)?\s*"
        r"([\d,]+(?:\.\d{1,2})?)"
    )

    match = re.search(
        amount_pattern,
        text,
        re.IGNORECASE,
    )

    if match:

        return float(
            match.group(1).replace(",", "")
        )

    currency_pattern = (
        r"(?:₹|rs\.?|inr)\s*"
        r"([\d,]+(?:\.\d{1,2})?)"
        r"|"
        r"([\d,]+(?:\.\d{1,2})?)\s*"
        r"(?:rupees?|rs\.?)\b"
    )

    match = re.search(
        currency_pattern,
        text,
        re.IGNORECASE,
    )

    if match:

        amount = match.group(1) or match.group(2)

        return float(amount.replace(",", ""))

    return None


# ==========================================================
# 8. PURCHASE DATE EXTRACTION
# ==========================================================

def extract_purchase_date(text: str):

    match = re.search(
        r"(?:date\s*[:=\-]?\s*)?"
        r"\b(\d{1,2}[-/.]\d{1,2}[-/.]\d{2,4}|"
        r"\d{4}-\d{2}-\d{2})\b",
        text,
        re.IGNORECASE,
    )

    if not match:
        return None

    date_string = match.group(1)

    formats = [
        "%d-%m-%Y",
        "%d/%m/%Y",
        "%d.%m.%Y",
        "%d-%m-%y",
        "%d/%m/%y",
        "%d.%m.%y",
        "%Y-%m-%d",
    ]

    for date_format in formats:

        try:

            return datetime.strptime(
                date_string,
                date_format,
            ).date()

        except ValueError:
            continue

    return None


# ==========================================================
# 9. MAIN BILL PARSER
# ==========================================================

def parse_bill_text(text: str) -> dict:
    """
    Convert OCR text into structured purchase information.
    All extracted fields must be reviewed before saving.
    """

    cleaned_text = clean_bill_text(text)

    lines = cleaned_text.splitlines()

    result = {
        "supplier_name": extract_supplier(lines),
        "item_name": extract_item(cleaned_text),
    }

    quantity, unit = extract_quantity_and_unit(
        cleaned_text
    )

    result["quantity"] = quantity
    result["unit"] = unit

    result["total_amount"] = extract_total_amount(
        cleaned_text
    )

    result["purchase_date"] = extract_purchase_date(
        cleaned_text
    )

    required_fields = [
        "supplier_name",
        "item_name",
        "quantity",
        "unit",
        "total_amount",
    ]

    result["missing_fields"] = [
        field
        for field in required_fields
        if result[field] is None
    ]

    return result
