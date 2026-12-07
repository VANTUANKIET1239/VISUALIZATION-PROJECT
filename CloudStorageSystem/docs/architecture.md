# Architecture

~~~mermaid
flowchart LR
    Browser["Browser / Razor UI"] --> MVC["MVC controllers + cookie auth + CSRF"]
    Client["External client"] --> API["REST controller + verified Bearer JWT"]
    MVC --> Auth["Supabase Auth adapter"]
    MVC --> Storage["Shared validation and Storage adapter"]
    API --> Storage
    Auth --> SupabaseAuth["Supabase Auth"]
    Storage --> RLS["Supabase Storage API and RLS"]
    RLS --> Public["Public bucket"]
    RLS --> Private["Private bucket"]
    MVC --> Runner["Bounded experiment worker"]
    Runner --> Storage
    Runner --> Files["Local fixtures outside web root"]
    Runner --> Reports["Atomic JSON reports"]
~~~

Controllers handle routing and presentation. The Storage service validates buckets, keys, and files. The transport creates a separate HTTPS request with the publishable `apikey` and current user token. Supabase evaluates RLS. The worker controls cancellation, concurrency, cleanup, and history. Razor and JavaScript output-encode untrusted filenames and metadata.

## Authentication

~~~mermaid
sequenceDiagram
    participant B as Browser
    participant M as MVC
    participant A as Supabase Auth
    B->>M: CSRF-protected email/password form
    M->>A: Sign in over HTTPS
    A-->>M: Identity, access token, refresh token
    M->>M: Keep tokens in the server session
    M-->>B: Secure protected cookie with opaque ID
    B->>M: Authorized request
    M->>A: Refresh near expiry if needed
~~~

## Upload

~~~mermaid
sequenceDiagram
    participant B as Browser/API client
    participant M as MVC/API
    participant S as Shared Storage service
    participant C as Supabase Storage
    B->>M: Multipart transfer
    M->>S: Current identity and file stream
    S->>S: Validate size, extension, MIME and content
    S->>C: Read bucket metadata to verify visibility
    S->>C: POST generated key with x-upsert false
    C->>C: Evaluate INSERT RLS
    C-->>S: Upload result
    M-->>B: File metadata or validation error
~~~

## Download and share

~~~mermaid
sequenceDiagram
    participant U as Owner
    participant M as MVC/API
    participant S as Supabase Storage
    U->>M: Download managed key
    M->>S: Read object with user JWT
    S->>S: Evaluate applicable SELECT policy
    S-->>M: Stream response
    M-->>U: Attachment response
    U->>M: Request a private signed URL
    M->>S: Verify bucket and sign authorized key
    S-->>M: Time-limited URL
    M-->>U: Protected application link and expiry
    U->>M: Open share link without signing in
    M->>M: Validate expiry and protected grant
    M->>S: Fetch signed object with fresh cache nonce
    M-->>U: Stream no-store attachment
~~~

The direct public read route works without a session. Public bucket listing and mutation require authorization. Private previews use authenticated application routes. Private shares require recipients to reach the application. The grant prevents use past expiry even when an earlier response could exist at the upstream CDN. [Supabase access control](https://supabase.com/docs/guides/storage/security/access-control) · [Signed URLs and CDN caching](https://supabase.com/docs/guides/storage/cdn/smart-cdn)
