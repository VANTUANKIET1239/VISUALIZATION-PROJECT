# Storage API

Use `/swagger` to view OpenAPI and authorize interactive requests. The API accepts `Authorization: Bearer <Supabase user access token>`. Keys in query parameters must be URL-encoded. Bucket names and keys are case-sensitive.

| Method and route | Input | Successful response |
| --- | --- | --- |
| GET `/api/storage/buckets` | None | 200 bucket status array with per-user counts and bytes when available |
| GET `/api/storage/{bucket}/objects` | `search`, `type`, `sort`, `page`, `pageSize` | 200 `{items,page,pageSize,total,partial}` |
| GET `/api/storage/{bucket}/metadata` | Query `key` | 200 object metadata |
| POST `/api/storage/{bucket}/upload` | Multipart `file` | 201 object metadata and `Location` |
| GET `/api/storage/{bucket}/download` | Query `key` | 200 attachment with content type and filename |
| DELETE `/api/storage/{bucket}/objects` | JSON `{"keys":["..."]}`, 1–50 keys | 200 per-key deletion outcomes |
| POST `/api/storage/{bucket}/signed-url` | JSON `{"key":"...","seconds":300}` | 200 `{url,expiresAt}` with an expiring application share URL |

Metadata includes `key`, `filename`, `contentType`, `size` in bytes, `createdAt`, `bucket`, optional `publicUrl`, and `category`. Page size defaults to 20 and allows up to 100. Filter types are `images`, `documents`, and `data`. Sort values include `newest`, `oldest`, `name`, `name-desc`, `largest`, and `smallest`. Supported signed durations are 60, 300, 900, and 3600 seconds within the configured ceiling.

A recipient can open a share URL without a cookie or Bearer token. The application checks expiry, fetches the underlying Supabase-signed object, and returns an attachment with `Cache-Control: no-store`.

ProblemDetails responses use 400 for invalid parameters, 401 for invalid or expired sign-in, 403 for denied access, 404 for unavailable resources, 409 for a conflict, 413 for size limits, 415 for invalid media, 429 for rate limits, 502/504 for upstream failures, 503 for missing configuration, and 507 when the provider reports a storage quota failure.

## curl examples

Set `BASE=https://localhost:7206`, `BUCKET=private-files`, and `TOKEN` to your own short-lived Supabase user access token. Keep the token outside shell history and shared output. Create a local `sample.json` containing valid JSON.

~~~sh
curl -H "Authorization: Bearer $TOKEN" "$BASE/api/storage/buckets"
curl -H "Authorization: Bearer $TOKEN" -F "file=@sample.json;type=application/json" "$BASE/api/storage/$BUCKET/upload"
curl -H "Authorization: Bearer $TOKEN" "$BASE/api/storage/$BUCKET/objects?type=data&sort=largest&page=1&pageSize=10"
~~~

Set `KEY` from the returned object key and use the delete example only on a fixture you created.

~~~sh
curl -G -H "Authorization: Bearer $TOKEN" --data-urlencode "key=$KEY" "$BASE/api/storage/$BUCKET/metadata"
curl -G -H "Authorization: Bearer $TOKEN" --data-urlencode "key=$KEY" -o downloaded.json "$BASE/api/storage/$BUCKET/download"
curl -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d "{\"key\":\"$KEY\",\"seconds\":300}" "$BASE/api/storage/$BUCKET/signed-url"
curl -X DELETE -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d "{\"keys\":[\"$KEY\"]}" "$BASE/api/storage/$BUCKET/objects"
~~~

[Supabase Storage REST reference](https://supabase.github.io/storage/)
