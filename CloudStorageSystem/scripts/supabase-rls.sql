-- Review existing policies before running this in the Supabase SQL Editor.
-- Edit both identifiers to match the already provisioned buckets.
begin;
do $policy$
declare
    public_bucket text := 'public-files';
    private_bucket text := 'private-files';
    scoped text;
    owns text;
    signed_read text;
begin
    if public_bucket = private_bucket
        or not exists (select 1 from storage.buckets where id = public_bucket and public is true)
        or not exists (select 1 from storage.buckets where id = private_bucket and public is false) then
        raise exception 'Verify that the two named buckets exist and have the intended visibility';
    end if;

    scoped := format('bucket_id in (%L, %L)', public_bucket, private_bucket);
    owns := $expr$
        (select auth.uid()) is not null
        and (select auth.jwt()->>'role') = 'authenticated'
        and coalesce((select auth.jwt()->>'is_anonymous'), 'false') <> 'true'
        and owner_id = (select auth.uid())::text
        and (storage.foldername(name))[1] = (select auth.uid())::text
        and (coalesce((storage.foldername(name))[2] in ('images', 'documents', 'data'), false)
            or ((storage.foldername(name))[2] = '_experiments'
                and (storage.foldername(name))[3] ~ '^[a-f0-9]{32}$'
                and (storage.foldername(name))[4] in ('images', 'documents', 'data')))
    $expr$;
    signed_read := format(
        '(bucket_id = %L or not coalesce(storage.allow_any_operation(array[''object.sign'', ''object.sign_many'']), false))',
        private_bucket);

    drop policy if exists cloudlab_scope_guard on storage.objects;
    drop policy if exists cloudlab_select_guard on storage.objects;
    drop policy if exists cloudlab_update_guard on storage.objects;
    drop policy if exists cloudlab_insert_owned on storage.objects;
    drop policy if exists cloudlab_select_owned on storage.objects;
    drop policy if exists cloudlab_delete_owned on storage.objects;
    drop policy if exists cloudlab_bucket_verification on storage.buckets;

    -- Restrictive guards also constrain existing permissive policies on these two buckets.
    execute format('create policy cloudlab_scope_guard on storage.objects as restrictive for all to public
        using (not (%s) or (%s)) with check (not (%s) or (%s))', scoped, owns, scoped, owns);
    execute format('create policy cloudlab_select_guard on storage.objects as restrictive for select to public
        using (not (%s) or %s)', scoped, signed_read);
    execute format('create policy cloudlab_update_guard on storage.objects as restrictive for update to public
        using (not (%s)) with check (not (%s))', scoped, scoped);
    execute format('create policy cloudlab_insert_owned on storage.objects for insert to authenticated
        with check ((%s) and (%s))', scoped, owns);
    execute format('create policy cloudlab_select_owned on storage.objects for select to authenticated
        using ((%s) and (%s))', scoped, owns);
    execute format('create policy cloudlab_delete_owned on storage.objects for delete to authenticated
        using ((%s) and (%s))', scoped, owns);
    execute format('create policy cloudlab_bucket_verification on storage.buckets for select to authenticated
        using (id in (%L, %L) and coalesce((select auth.jwt()->>''is_anonymous''), ''false'') <> ''true'')',
        public_bucket, private_bucket);
end
$policy$;
commit;
