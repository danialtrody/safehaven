from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from src.services.notification_service import NotificationService


def _make_service(sid="ACtest", token="token123", from_num="whatsapp:+14155238886"):
    svc = NotificationService()
    svc.account_sid = sid
    svc.auth_token = token
    svc.from_number = from_num
    return svc


def _mock_client(post_return=None, post_side_effect=None):
    """Return a patched httpx.AsyncClient context manager."""
    instance = AsyncMock()
    if post_side_effect is not None:
        instance.post = AsyncMock(side_effect=post_side_effect)
    else:
        mock_response = MagicMock()
        mock_response.raise_for_status = MagicMock()
        instance.post = AsyncMock(return_value=post_return or mock_response)

    cls = MagicMock()
    cls.return_value.__aenter__ = AsyncMock(return_value=instance)
    cls.return_value.__aexit__ = AsyncMock(return_value=False)
    return cls, instance


# ── credentials missing ───────────────────────────────────────────────────────

async def test_send_skips_when_account_sid_missing():
    svc = _make_service(sid="")
    cls, instance = _mock_client()
    with patch("src.services.notification_service.httpx.AsyncClient", cls):
        await svc.send_whatsapp_message("+1234567890", "Hello")
    instance.post.assert_not_awaited()


async def test_send_skips_when_auth_token_missing():
    svc = _make_service(token="")
    cls, instance = _mock_client()
    with patch("src.services.notification_service.httpx.AsyncClient", cls):
        await svc.send_whatsapp_message("+1234567890", "Hello")
    instance.post.assert_not_awaited()


async def test_send_skips_when_from_number_missing():
    svc = _make_service(from_num=None)
    cls, instance = _mock_client()
    with patch("src.services.notification_service.httpx.AsyncClient", cls):
        await svc.send_whatsapp_message("+1234567890", "Hello")
    instance.post.assert_not_awaited()


# ── successful send ───────────────────────────────────────────────────────────

async def test_send_calls_twilio_url():
    svc = _make_service()
    cls, instance = _mock_client()
    with patch("src.services.notification_service.httpx.AsyncClient", cls):
        await svc.send_whatsapp_message("+1234567890", "Test body")

    instance.post.assert_awaited_once()
    url = instance.post.call_args.args[0]
    assert "ACtest" in url
    assert "Messages.json" in url


async def test_send_correct_payload():
    svc = _make_service()
    cls, instance = _mock_client()
    with patch("src.services.notification_service.httpx.AsyncClient", cls):
        await svc.send_whatsapp_message("+1234567890", "Test body")

    payload = instance.post.call_args.kwargs["data"]
    assert payload["To"] == "whatsapp:+1234567890"
    assert payload["Body"] == "Test body"
    assert payload["From"] == "whatsapp:+14155238886"


async def test_send_uses_basic_auth():
    svc = _make_service()
    cls, instance = _mock_client()
    with patch("src.services.notification_service.httpx.AsyncClient", cls):
        await svc.send_whatsapp_message("+1234567890", "Test")

    auth = instance.post.call_args.kwargs["auth"]
    assert auth == ("ACtest", "token123")


# ── phone normalisation ───────────────────────────────────────────────────────

async def test_send_normalises_local_phone_without_plus():
    svc = _make_service()
    cls, instance = _mock_client()
    with patch("src.services.notification_service.httpx.AsyncClient", cls):
        await svc.send_whatsapp_message("0501234567", "Test")

    payload = instance.post.call_args.kwargs["data"]
    assert payload["To"] == "whatsapp:+972501234567"


async def test_send_keeps_phone_that_already_has_plus():
    svc = _make_service()
    cls, instance = _mock_client()
    with patch("src.services.notification_service.httpx.AsyncClient", cls):
        await svc.send_whatsapp_message("+441234567890", "Test")

    payload = instance.post.call_args.kwargs["data"]
    assert payload["To"] == "whatsapp:+441234567890"


# ── error handling ────────────────────────────────────────────────────────────

async def test_send_handles_http_status_error_without_raising():
    svc = _make_service()
    mock_response = MagicMock()
    mock_response.status_code = 400
    mock_response.text = "Bad Request"
    cls, _ = _mock_client(
        post_side_effect=httpx.HTTPStatusError(
            "error", request=MagicMock(), response=mock_response
        )
    )
    with patch("src.services.notification_service.httpx.AsyncClient", cls):
        await svc.send_whatsapp_message("+1234567890", "Test")  # must not raise


async def test_send_handles_request_error_without_raising():
    svc = _make_service()
    cls, _ = _mock_client(
        post_side_effect=httpx.RequestError("Connection failed", request=MagicMock())
    )
    with patch("src.services.notification_service.httpx.AsyncClient", cls):
        await svc.send_whatsapp_message("+1234567890", "Test")  # must not raise
