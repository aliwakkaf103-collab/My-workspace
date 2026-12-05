# Stubs M02: Google sign-in in the Android app

Source: `04-sections/M02-google-signin-android/HANDOFF.md`.

## Existing tests to keep green
- `tests/unit/test_google_signin.py`, `tests/unit/test_google_signin_nonce.py`
- JVM: `apps/android/app/src/test/java/com/a30/executive/WebPolicyTest.kt` (`isExternalAuth` is tested at line 28 per the handoff)

## New test stubs
| Name | Asserts | Fakes |
|---|---|---|
| `WebPolicyTest.googleHostGoesToCustomTab` | A Google auth URL routes to the custom tab, not in the WebView. | Pure function, none. |
| `WebPolicyTest.siteHostStaysInApp` | The site's own host stays in the WebView. | None. |
| `WebPolicyTest.lookAlikeHostsDoNotMatch` | A host ending in `evilaccounts.google.com`, a userinfo URL and a different scheme do not match `isExternalAuth`. | None. |
| `DeepLinkParserTest.validTicketAccepted` | A well-formed return link yields a ticket or nonce value. | None. |
| `DeepLinkParserTest.missingOrWrongNonceIsError` | A missing or wrong nonce yields an explicit error state (visible message), never a silent retry loop. | None. |
| `DeepLinkParserTest.nonceNeverLogged` | Logged text for a deep link goes through `WebPolicy.redactUrl`; the nonce is absent. | Capturing logger. |
| `test_google_signin_nonce_single_use` (extend `test_google_signin_nonce.py`) | A nonce works once and expires. | Injected clock. |

## Fakes and injection points
All routing and parsing stay pure functions so JVM tests need no Android runtime. Keep the verification rules in `apps/api/app/services/google_signin.py` untouched.

## Not stubbable
The consent screen, the custom tab and the return into the WebView, on an emulator and on the owner's phone (evidence tagged separately); Google OAuth client redirect registration. Without that evidence the status is `untested`. The emulator WebView is Chrome 83.

## Not verified
Exact function names in `WebPolicy` other than `isExternalAuth` and `redactUrl` were not checked for this page.
