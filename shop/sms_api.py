import json
import hmac
from django.conf import settings
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST
from .sms_models import SmsMessage

def _authorized(request):
    expected = getattr(settings, "ARN_SMS_DEVICE_TOKEN", "")
    supplied = request.headers.get("Authorization", "")
    if not expected or not supplied.startswith("Bearer "):
        return False
    return hmac.compare_digest(supplied[7:].strip(), expected)

@csrf_exempt
@require_GET
def next_message(request):
    if not _authorized(request):
        return JsonResponse({"error": "unauthorized"}, status=401)
    # SQLite does not support SELECT FOR UPDATE SKIP LOCKED. A conditional update
    # ensures only one device poll can successfully claim a queued row.
    candidate = SmsMessage.objects.filter(status="queued").order_by("created_at").first()
    if not candidate:
        return JsonResponse({"message": None})
    updated = SmsMessage.objects.filter(pk=candidate.pk, status="queued").update(
        status="claimed", claimed_at=timezone.now(), attempts=candidate.attempts + 1
    )
    if not updated:
        return JsonResponse({"message": None})
    candidate.refresh_from_db()
    return JsonResponse({
        "message": {
            "id": candidate.pk,
            "to": candidate.recipient,
            "body": candidate.body,
        }
    })

@csrf_exempt
@require_POST
def message_result(request):
    if not _authorized(request):
        return JsonResponse({"error": "unauthorized"}, status=401)
    try:
        payload = json.loads(request.body.decode("utf-8"))
        message_id = int(payload["id"])
        status = payload["status"]
        if status not in ("sent", "failed"):
            raise ValueError("invalid status")
    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        return JsonResponse({"error": "invalid_payload"}, status=400)
    updated = SmsMessage.objects.filter(pk=message_id, status="claimed").update(
        status=status,
        error=str(payload.get("error", ""))[:500] if status == "failed" else "",
        provider_message_id=str(payload.get("provider_message_id", ""))[:100],
        finished_at=timezone.now(),
    )
    if not updated:
        return JsonResponse({"error": "message_not_claimed"}, status=409)
    return JsonResponse({"ok": True})
