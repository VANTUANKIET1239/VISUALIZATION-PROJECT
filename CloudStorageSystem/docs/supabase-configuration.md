# Supabase configuration

## Existing buckets

Use the existing bucket IDs. In a new environment, create each missing bucket manually under **Storage → New bucket**. Configure one public and one private. If bucket-level upload restrictions apply, allow `image/jpeg`, `image/png`, `application/pdf`, and `application/json`, and align both size ceilings. [Storage bucket fundamentals](https://supabase.com/docs/guides/storage/buckets/fundamentals)

The [RLS script](../scripts/supabase-rls.sql) checks live visibility and provisions policies. It does not modify bucket configuration or object data. Review existing policies and edit the two identifiers before running the SQL manually. Restrictive guards protect the configured buckets even with additional permissive policies. This can affect other apps that already use these buckets. Review their access before applying the script.

Policies require a non-anonymous user, matching `owner_id` and `auth.uid()`, and the same user ID as the first key segment. Dashboard and service-key uploads can lack a user owner. Keep ownership rules when those files are absent from app listings. [Storage ownership](https://supabase.com/docs/guides/storage/security/ownership) · [Storage access control](https://supabase.com/docs/guides/storage/security/access-control)

### Upload cannot verify the destination bucket

CloudLab checks the bucket metadata before sending file bytes so a private upload cannot be routed to a bucket marked public. A 404 from the bucket check can mean that the configured ID differs from the real ID or that the signed-in role cannot read the bucket row. Use these read-only queries in the correct Supabase project's SQL Editor.

~~~sql
select id, name, public
from storage.buckets
order by id;

select tablename, policyname, cmd, roles
from pg_policies
where schemaname = 'storage'
  and policyname in ('cloudlab_bucket_verification', 'cloudlab_insert_owned')
order by tablename, policyname;
~~~

Match the bucket IDs in CloudLab and the RLS script to the first result. If the verification policy is absent, review and apply the script. The verification policy grants SELECT on the two bucket rows to signed-in users. Uploading also requires the separate INSERT policy on `storage.objects`. [Supabase bucket retrieval permissions](https://supabase.com/docs/guides/storage/security/access-control#access-policies)

## Email confirmation and recovery

Enable the email/password provider and set the Auth Site URL to the app's exact HTTPS origin. Update **Confirm signup** if confirmation is enabled and update **Reset password** for recovery. Use a working SMTP sender and account for Auth email rate limits.

~~~text
{{ .SiteURL }}/Account/Verify?token_hash={{ .TokenHash }}&type=email
{{ .SiteURL }}/Account/Verify?token_hash={{ .TokenHash }}&type=recovery
~~~

The app exchanges the hash only after the user clicks Continue. Exclude verification query strings from proxy and access logs. [Supabase Auth](https://supabase.com/docs/guides/auth) · [Email templates](https://supabase.com/docs/guides/auth/auth-email-templates)

### An email confirmation link does not open CloudLab

For a project dedicated to the local CloudLab environment, open **Authentication → URL Configuration** and set **Site URL** to `https://localhost:7206`. In **Authentication → Email Templates → Confirm signup**, use the following HTML link.

~~~html
<a href="{{ .SiteURL }}/Account/Verify?token_hash={{ .TokenHash }}&amp;type=email">Confirm email</a>
~~~

Keep CloudLab running and open its sign-in page on the same computer. Use **Resend confirmation email**, open the newest message, and click **Continue** on the CloudLab confirmation page. An email sent before updating the template still contains the earlier address. If the browser reports a certificate problem on the local sign-in page, check that the development HTTPS certificate is trusted. [Redirect URLs](https://supabase.com/docs/guides/auth/redirect-urls) · [Development HTTPS certificates](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-dev-certs)

## Trusted administrator assignment

Have a project owner set the target Auth user's `app_metadata.role` to `administrator` using the Supabase Auth Admin API from a separate secured environment. It accepts an `app_metadata` object with `{"role":"administrator"}` for the chosen existing user ID. Keep the administrative credential outside the application. Sign in again after role changes. Ordinary and test accounts use no administrator metadata. [Supabase Auth Admin user update](https://supabase.com/docs/reference/javascript/auth-admin-updateuserbyid)

## Test accounts and quota

Create and confirm two dedicated ordinary users. Set `SecurityTests:Enabled`, `SecurityTests:OwnerEmail`, `SecurityTests:OwnerPassword`, `SecurityTests:SecondEmail`, and `SecurityTests:SecondPassword` via secrets. The browser-policy checks need the app to listen on `https://localhost` with a certificate trusted by the host. Verify the intended test user's isolated prefix and the project's actual storage headroom before experiments.
