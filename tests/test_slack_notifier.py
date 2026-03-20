import pytest
import respx
import httpx
from unittest.mock import patch


CHANGES = [
    {"field": "version", "old_value": "1.0.0", "new_value": "1.1.0"},
    {"field": "whats_new", "old_value": "버그 수정", "new_value": "신기능 추가"},
]


@pytest.mark.asyncio
@respx.mock
async def test_notify_sends_to_webhook():
    webhook_url = "https://hooks.slack.com/test"
    respx.post(webhook_url).mock(return_value=httpx.Response(200, text="ok"))

    with patch.dict("os.environ", {"SLACK_WEBHOOK_URL": webhook_url}):
        from services import slack_notifier
        import importlib
        importlib.reload(slack_notifier)
        await slack_notifier.notify("말해보카", CHANGES)

    assert respx.calls.call_count == 1
    request = respx.calls[0].request
    body = request.content.decode()
    assert "말해보카" in body
    assert "version" in body


@pytest.mark.asyncio
async def test_notify_silent_when_no_webhook():
    with patch.dict("os.environ", {}, clear=True):
        import os
        os.environ.pop("SLACK_WEBHOOK_URL", None)
        from services import slack_notifier
        import importlib
        importlib.reload(slack_notifier)
        await slack_notifier.notify("말해보카", CHANGES)
