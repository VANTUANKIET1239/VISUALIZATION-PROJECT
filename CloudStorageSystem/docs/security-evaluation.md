# Security evaluation

Start from two purpose-created ordinary accounts. Use the Security Testing page from an Administrator account. Confirm scope with the project owner and review the actual bucket IDs. Live requests operate on generated fixtures, use the publishable key and ordinary tokens, and are limited to configured resources and the app's own HTTPS loopback listener. Checks should never use an existing file as their target.

## Case matrix

| ID | Evidence sought | Expected |
| --- | --- | --- |
| TC01 | Authenticated valid upload | Allowed |
| TC02 | Sessionless upload to generated key | Denied |
| TC03 | Sessionless public URL read | Allowed |
| TC04 | Sessionless private route read | Denied |
| TC05 | Owner private read | Allowed |
| TC06 | Second user private read | Denied |
| TC07 | Fresh signed URL request | Allowed |
| TC08 | Expired signed URL via fresh cache-bypassed request | Denied |
| TC09 | Unsupported extension validation | Denied |
| TC10 | Oversize validation | Denied |
| TC11 | File signature validation | Denied |
| TC12 | Owner deletion of generated fixture | Allowed |
| TC13 | Second user deletion of generated fixture | Denied |
| TC14 | Application key traversal validation | Denied |
| TC15 | Invalid token on private read | Denied |
| TC16 | Second user signs the owner's private fixture | Denied |
| TC17 | Ordinary cookie session requests administration | Denied |
| TC18 | SHA-256 of the private fixture after download | Matched |
| TC19 | Second user replacement of a generated fixture | Denied |
| TC20 | Cookie-authenticated mutation with absent anti-forgery token | Denied |

TC09–TC11 and TC14 execute the application's own validation functions and have no HTTP status. Cross-user checks are skipped if the second identity is unavailable. TC17 and TC20 require an app-owned `https://localhost` binding with a trusted certificate. TC08 requests a short-lived link, waits beyond expiry, and sends a new request with a unique cache nonce. The pass rate uses `Pass / (Pass + Fail)`. Skips remain visible. Inspect the actual HTTP status and reason for unexpected responses, including rate limits and unavailable fixtures.

The report stores the case ID, expected and observed outcomes, duration, UTC timestamp, applicable response code, and sanitized notes. Signed URL tokens, session credentials, and real user file content stay out of exports.

## Results

Fill from a real CSV export. Include the environment, SQL review date, accounts' roles, case coverage, skipped cases, and remediation or repeat runs for failures. A bounded regression suite provides evidence for these tested scenarios. It does not establish general system security.
