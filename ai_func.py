import asyncio
import base64
import json
import logging
import os
import re
from typing import Optional

from openai import AsyncOpenAI
from pydantic import BaseModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)



class ReceiptResult(BaseModel):
    is_receipt: bool = False
    amount: Optional[str] = None
    from_card: Optional[str] = None
    to_card: Optional[str] = None
    card_owner: Optional[str] = None
    receipt_time: Optional[str] = None

async_client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))



async def ai_receipt_reader_async(image_bytes: Optional[bytes]) -> ReceiptResult:
    system_prompt = (
        "You are a financial receipt analyzer.\n"
        "Task: Determine if the image is a payment receipt or transfer check.\n"
        "If it is a receipt, extract:\n"
        "- amount (paid amount)\n"
        "- from_card (sender card number if visible)\n"
        "- to_card (receiver card number if visible)\n"
        "- card_owner (receiver or card owner name if visible)\n"
        "- receipt_time (payment date/time shown on the receipt if visible)\n\n"
        "Return ONLY valid JSON with exactly these keys:\n"
        "is_receipt, amount, from_card, to_card, card_owner, receipt_time\n\n"
        "Rules:\n"
        "- If the image is NOT a payment receipt return is_receipt=false and other fields null\n"
        "- Do not add explanations\n"
        "- Extract values exactly as shown in the image\n"
        "- receipt_time must be the payment time/date visible on the receipt\n"
        "- If only time is visible, return only time\n"
        "- If only date is visible, return only date\n"
        "- If both date and time are visible, return both in one string exactly as shown\n"
        "- If payment time is not visible, return null for receipt_time\n"
    )

    if not image_bytes:
        return ReceiptResult()

    try:
        b64 = base64.b64encode(image_bytes).decode("utf-8")
        data_url = f"data:image/png;base64,{b64}"

        res = await async_client.chat.completions.create(
            model="gpt-5",
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Analyze this payment receipt image"},
                        {"type": "image_url", "image_url": {"url": data_url}},
                    ],
                },
            ],
            response_format={"type": "json_object"},
        )

        raw = (res.choices[0].message.content or "").strip()
        data = json.loads(raw)
        return ReceiptResult(**data)

    except Exception:
        logger.exception("Receipt recognition failed")
        return ReceiptResult()



OWNER_CARDS_LIST = [
    {"card": "9860170104893558", "name": "Isroiljon Abdullayev"},
    {"card": "5614681603573530", "name": "Isroiljon Abdullayev"},
    {"card": "9860130162925320", "name": "Khayrulla Lutfillayev"},
]


def normalize_text(value: Optional[str]) -> str:
    if not value:
        return ""
    value = value.lower().strip()
    value = value.replace("’", "'").replace("`", "'")
    value = re.sub(r"[^a-zа-я0-9\s.'-]", "", value, flags=re.IGNORECASE)
    value = re.sub(r"\s+", " ", value).strip()
    return value


def extract_last_digits(card_value: Optional[str], count: int = 4) -> str:
    if not card_value:
        return ""
    digits = "".join(re.findall(r"\d", card_value))
    return digits[-count:] if digits else ""


def is_owner_name_match(receipt_owner: Optional[str], owner_name: Optional[str]) -> bool:
    receipt_owner_norm = normalize_text(receipt_owner)
    owner_name_norm = normalize_text(owner_name)

    if not receipt_owner_norm or not owner_name_norm:
        return False

    # To'liq teng bo'lsa
    if receipt_owner_norm == owner_name_norm:
        return True

    # "Khayrulla L." vs "Khayrulla Lutfillayev"
    receipt_parts = receipt_owner_norm.split()
    owner_parts = owner_name_norm.split()

    if not receipt_parts or not owner_parts:
        return False

    receipt_first = receipt_parts[0]
    owner_first = owner_parts[0]

    if receipt_first != owner_first:
        return False

    receipt_last_initial = ""
    if len(receipt_parts) > 1 and receipt_parts[1]:
        receipt_last_initial = receipt_parts[1][0]

    owner_last_initial = ""
    if len(owner_parts) > 1 and owner_parts[1]:
        owner_last_initial = owner_parts[1][0]

    if receipt_last_initial and owner_last_initial and receipt_last_initial == owner_last_initial:
        return True

    return False


def parse_amount_to_float(amount: Optional[str]) -> Optional[float]:
    if not amount:
        return None

    cleaned = amount.upper().strip()
    cleaned = cleaned.replace("UZS", "")
    cleaned = cleaned.replace("SO'M", "")
    cleaned = cleaned.replace("SOʻM", "")
    cleaned = cleaned.replace("SUM", "")
    cleaned = cleaned.replace("СУМ", "")
    cleaned = cleaned.replace(" ", "")
    cleaned = cleaned.replace(",", "")

    cleaned = re.sub(r"[^0-9.]", "", cleaned)

    if not cleaned:
        return None

    try:
        return float(cleaned)
    except ValueError:
        return None

def find_matching_owner(to_card: Optional[str], card_owner: Optional[str]) -> Optional[dict]:
    receipt_last4 = extract_last_digits(to_card, 4)

    for owner in OWNER_CARDS_LIST:
        owner_last4 = extract_last_digits(owner["card"], 4)

        card_match = receipt_last4 and receipt_last4 == owner_last4
        name_match = is_owner_name_match(card_owner, owner["name"])

        if card_match or name_match:
            return owner

    return None
async def main():
    with open("img_3.png", "rb") as f:
        image_bytes = f.read()

    receipt_result = await ai_receipt_reader_async(image_bytes)

    if not receipt_result.is_receipt:
        print("Yuborilgan rasm to‘lov cheki sifatida aniqlanmadi.")
        return

    matched_owner = find_matching_owner(
        to_card=receipt_result.to_card,
        card_owner=receipt_result.card_owner,
    )

    if matched_owner:
       print(
            "✅ To‘lov tasdiqlandi.\n\n"
            f"Karta: {receipt_result.to_card}\n"
            f"Karta egasi: {receipt_result.card_owner}",

        )
    else:
        print(
            "❌ Chekdagi qabul qiluvchi karta yoki karta egasi bizning kartalarga mos kelmadi.\n"
            "Iltimos, to‘lov rekvizitlarini tekshirib qayta yuboring."
        )
        return


# if __name__ == "__main__":
#     asyncio.run(main())