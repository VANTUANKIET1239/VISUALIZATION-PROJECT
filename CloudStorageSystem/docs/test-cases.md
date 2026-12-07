# Automated and manual tests

~~~sh
dotnet test --filter "Category!=Live"
~~~

Unit tests cover file type and size, JSON parsing, file signatures, safe keys and ownership, SHA-256, benchmark statistics, and session isolation. Mocked HTTP tests exercise Storage and Auth contracts and the MVC/API request pipeline without Supabase. The benchmark pipeline verifies local/cloud fixture cleanup against canned Storage responses.

## Optional live integration

Use a dedicated ordinary account and authorized test resources with the reviewed RLS policies. Configure these environment values for the test process via a secure mechanism.

| Setting | Value |
| --- | --- |
| `CLOUDLAB_LIVE_TESTS` | `1` to enable the opt-in test |
| `Supabase__Url` | Authorized Supabase HTTPS origin |
| `Supabase__PublishableKey` | Publishable key |
| `Supabase__PublicBucket` and `Supabase__PrivateBucket` | Override the default bucket IDs when necessary |
| `SecurityTests__OwnerEmail` and `SecurityTests__OwnerPassword` | Dedicated confirmed ordinary account |

~~~sh
dotnet test --filter Category=Live
~~~

The live test verifies both buckets, uploads a generated object under the test account, downloads and hashes it, requests a signed URL, and removes that exact fixture. The test fails if cleanup is unconfirmed. Use the in-app [security suite](security-evaluation.md) for expired URLs, separate identities, and the wider case matrix.

## Browser acceptance cases

- Register, confirm email, sign in, edit profile, sign out, and reset a password with the configured email template.
- Verify the dashboard with an ordinary account and an administrator. Confirm ordinary users are denied administrative routes.
- Check an image, PDF, and JSON upload, a multi-file upload containing a rejected file, search, sorting, pagination, preview, and both download routes.
- Share a private object for 60 seconds, copy its link, open it signed out, then use a fresh request after expiry.
- Confirm individual and bulk deletions using only your test fixtures.
- Run a small matched sequential/concurrent benchmark, cancel a test run, and check history and exports. Review the security results and skip reasons.
- Test keyboard navigation, narrow layouts, focus visibility, and dark mode.
