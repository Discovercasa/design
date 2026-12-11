-- Documentos: no per-file size limit in the private storage bucket (user 2026-12-10: «dont worry about the 50MB limit
-- you can go above it no worries» … «aliás remove esse limite»). Client pages carry their 360° photos and the
-- apartment renders inside the HTML and pass 50 MB. The Supabase project's global upload limit still applies.
-- The hub's Documents upload no longer checks the size either (public/js/hub/app.js, LIMITE_DOCUMENTOS).
update storage.buckets set file_size_limit = null where id = 'documentos';
