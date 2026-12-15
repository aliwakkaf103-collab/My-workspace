"""Provenance for direct, read-only replies sourced outside A30."""
import os
import re

from app.helpers import parse_json_field

KIND = 'external_provider_reply'
STATUS_KIND = 'public_lookup_status'
LOOKUP_KINDS = frozenset({KIND,STATUS_KIND})
PLACEHOLDER = '[A read-only external lookup result was displayed; its content is omitted from model history.]'


class ProviderReply(str):
    def __new__(cls, text: str, provider: str):
        value = super().__new__(cls, text)
        value.provider = provider
        return value


class ProviderStatus(str):
    """Local discovery or unavailable response, never a claim of upstream verification."""


def has_provenance(attachments) -> bool:
    items = parse_json_field(attachments, default=[])
    return isinstance(items, list) and any(isinstance(x, dict) and x.get('type') == 'grounding_source' and x.get('kind') == KIND for x in items)


def for_history(row) -> str:
    if row['sender_type'] != 'user' and has_provenance(row['attachments']):
        return PLACEHOLDER
    return str(row['content'])


def provider_allowlist(tenant_id: str, user_id: str | None) -> frozenset[str]:
    """Default-off Wikimedia pilot, only for a configured authenticated user in one tenant."""
    if os.getenv('A30_PUBLIC_PROVIDER_LOOKUPS', '').strip().lower() not in {'1', 'true'}:
        return frozenset()
    if os.getenv('A30_PUBLIC_PROVIDER_ALLOWLIST', '').strip() != 'wiki-ar-pageviews':
        return frozenset()
    target_tenant = os.getenv('A30_PUBLIC_PROVIDER_PILOT_TENANT_ID', '').strip()
    target_user = os.getenv('A30_PUBLIC_PROVIDER_PILOT_USER_ID', '').strip()
    if not all(re.fullmatch(r'[A-Za-z0-9-]{1,64}', x) for x in (target_tenant, target_user)):
        return frozenset()
    return frozenset({'wiki-ar-pageviews'}) if (tenant_id, user_id) == (target_tenant, target_user) else frozenset()
