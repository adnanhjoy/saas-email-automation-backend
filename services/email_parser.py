import re
from datetime import datetime, date
from typing import Optional


class EmailParserService:
    BOOKING_KEYWORDS = [
        "booking", "confirmation", "reservation", "itinerary",
        "travel", "tour", "trip", "vacation", "flight",
        "hotel", "accommodation", "check-in", "checkin",
        "e-ticket", "eticket", "boarding pass", "receipt",
    ]

    TRAVEL_KEYWORDS = [
        "departure", "arrival", "destination", "traveler",
        "passenger", "guest", "reservation number",
        "booking id", "booking reference", "confirmation number",
        "tour name", "tour date", "travel date",
    ]

    def is_booking_email(self, subject: str, body: str) -> bool:
        text = f"{subject} {body}".lower()
        keyword_count = sum(1 for kw in self.BOOKING_KEYWORDS if kw in text)
        travel_count = sum(1 for kw in self.TRAVEL_KEYWORDS if kw in text)
        return keyword_count >= 2 or (keyword_count >= 1 and travel_count >= 1)

    def extract_booking_data(self, subject: str, body: str) -> dict:
        return {
            "tour_name": self._extract_tour_name(subject, body),
            "traveler_name": self._extract_traveler_name(body),
            "location": self._extract_location(body),
            "travel_date": self._extract_date(body),
            "booking_id": self._extract_booking_id(body),
        }

    def _extract_tour_name(self, subject: str, body: str) -> Optional[str]:
        patterns = [
            r"(?:tour|trip|vacation)\s*(?:name|:)?\s*([A-Za-z0-9\s\-]{3,60})",
            r"booking\s*(?:for|confirmation)\s*(?::|for)\s*([A-Za-z0-9\s\-]{3,60})",
            r"subject:\s*([A-Za-z0-9\s\-]*(?:tour|trip|vacation)[A-Za-z0-9\s\-]*)",
        ]
        text = f"{subject}\n{body}"
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None

    def _extract_traveler_name(self, body: str) -> Optional[str]:
        patterns = [
            r"(?:traveler|passenger|guest|name)\s*(?::|is|name)\s*([A-Za-z\s\.]{2,50})",
            r"(?:booked by|booked for|under the name)\s*(?::|of|:)\s*([A-Za-z\s\.]{2,50})",
        ]
        for pattern in patterns:
            match = re.search(pattern, body, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return self._extract_from_email_header(body)

    def _extract_from_email_header(self, body: str) -> Optional[str]:
        for line in body.split("\n"):
            line = line.strip()
            if line.lower().startswith("dear"):
                name = line[4:].strip().rstrip(",").strip()
                if 2 <= len(name) <= 50:
                    return name
        return None

    def _extract_location(self, body: str) -> Optional[str]:
        patterns = [
            r"(?:location|destination|place)\s*(?::|is|:)\s*([A-Za-z\s,]{3,60})",
            r"(?:to|in|at)\s+([A-Z][a-z]+(?:\s[A-Z][a-z]+)*)",
            r"(?:arriving in|departing from)\s+([A-Za-z\s,]{3,60})",
        ]
        for pattern in patterns:
            match = re.search(pattern, body, re.IGNORECASE)
            if match:
                loc = match.group(1).strip()
                if len(loc) > 3 and "dear" not in loc.lower():
                    return loc
        return None

    def _extract_date(self, body: str) -> Optional[date]:
        patterns = [
            r"(?:travel date|tour date|date of travel|departure date|date)\s*(?::|is|:)\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
            r"(?:travel date|tour date|date of travel|departure date)\s*(?::|is|:)\s*(\d{4}[/-]\d{1,2}[/-]\d{1,2})",
            r"(\d{1,2}(?:st|nd|rd|th)?\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{4})",
        ]
        for pattern in patterns:
            match = re.search(pattern, body, re.IGNORECASE)
            if match:
                date_str = match.group(1).strip()
                for fmt in ["%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y", "%d %B %Y", "%d %b %Y"]:
                    try:
                        return datetime.strptime(date_str, fmt).date()
                    except ValueError:
                        continue
        return None

    def _extract_booking_id(self, body: str) -> Optional[str]:
        patterns = [
            r"(?:booking id|booking reference|confirmation number|reservation number|booking no|booking #)\s*(?::|is|:|\s)\s*([A-Z0-9\-]{4,20})",
            r"(?:booking|confirmation|reservation)\s*(?:id|ref|number|#|no)[:\s]*([A-Z0-9\-]{4,20})",
        ]
        for pattern in patterns:
            match = re.search(pattern, body, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
