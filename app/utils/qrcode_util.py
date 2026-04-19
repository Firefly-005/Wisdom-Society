import qrcode
import io
import base64
import json
import hashlib
from datetime import datetime
from typing import Optional


class QRCodeUtil:
    @staticmethod
    def generate_qrcode_base64(data: str, size: int = 10, border: int = 2) -> str:
        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=size,
            border=border,
        )
        qr.add_data(data)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        img_base64 = base64.b64encode(buffered.getvalue()).decode()

        return f"data:image/png;base64,{img_base64}"

    @staticmethod
    def generate_checkin_qrcode(event_id: str, club_id: str, secret_key: str = "sns_list_2024") -> str:
        timestamp = int(datetime.now().timestamp())
        sign_data = f"{event_id}:{club_id}:{timestamp}:{secret_key}"
        signature = hashlib.sha256(sign_data.encode()).hexdigest()[:32]

        qr_data = json.dumps({
            "type": "checkin",
            "event_id": event_id,
            "club_id": club_id,
            "timestamp": timestamp,
            "signature": signature
        })

        return qr_data

    @staticmethod
    def verify_checkin_qrcode(qr_data: str, secret_key: str = "sns_list_2024") -> Optional[dict]:
        try:
            data = json.loads(qr_data)
            if data.get("type") != "checkin":
                return None

            timestamp = data.get("timestamp")
            if not timestamp:
                return None

            current_time = int(datetime.now().timestamp())
            if current_time - timestamp > 300:
                return None

            event_id = data.get("event_id")
            club_id = data.get("club_id")
            provided_signature = data.get("signature")

            sign_data = f"{event_id}:{club_id}:{timestamp}:{secret_key}"
            expected_signature = hashlib.sha256(sign_data.encode()).hexdigest()[:32]

            if provided_signature != expected_signature:
                return None

            return {"event_id": event_id, "club_id": club_id, "timestamp": timestamp}
        except:
            return None