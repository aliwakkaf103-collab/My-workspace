"""SOC response-action dropdown options must be localized.

The incident-response form rendered raw API values (revoke_session, block_ip,
...) as option labels in an otherwise localized screen.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCREEN = ROOT / "apps" / "web" / "src" / "screens" / "SocSecurityScreen.tsx"
TRANSLATIONS = ROOT / "apps" / "web" / "src" / "i18n" / "translations.ts"

KEYS = ["socActionRevokeSession", "socActionBlockIp", "socActionRotateCredential", "socActionIsolateWorkload", "socActionNotifySoc"]


def test_no_raw_response_action_labels():
    src = SCREEN.read_text(encoding="utf-8")
    for raw in [">revoke_session<", ">block_ip<", ">rotate_credential<", ">isolate_workload<", ">notify_soc<"]:
        assert raw not in src


def test_action_keys_in_both_locales():
    t = TRANSLATIONS.read_text(encoding="utf-8")
    for k in KEYS:
        assert len(re.findall(rf"\b{k}:", t)) == 2, k


def test_label_map_covers_actions():
    src = SCREEN.read_text(encoding="utf-8")
    for v in ["revoke_session", "block_ip", "rotate_credential", "isolate_workload", "notify_soc"]:
        assert f'{v}: "socAction' in src
