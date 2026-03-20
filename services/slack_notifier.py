import json
import logging
import os
import httpx

logger = logging.getLogger(__name__)


async def notify(app_name: str, changes: list[dict]) -> None:
    webhook_url = os.environ.get("SLACK_WEBHOOK_URL")
    if not webhook_url:
        logger.warning("SLACK_WEBHOOK_URL not set — skipping notification")
        return

    change_lines = "\n".join(
        f"• *{c['field']}*: `{c['old_value']}` → `{c['new_value']}`" for c in changes
    )
    payload = {
        "blocks": [
            {"type": "header", "text": {"type": "plain_text", "text": f"[{app_name}] 변경 감지"}},
            {"type": "section", "text": {"type": "mrkdwn", "text": change_lines}},
        ]
    }

    async with httpx.AsyncClient() as client:
        resp = await client.post(webhook_url, content=json.dumps(payload, ensure_ascii=False), headers={"Content-Type": "application/json"})
        resp.raise_for_status()
