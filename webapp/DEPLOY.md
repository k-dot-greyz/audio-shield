# Deploying to Hostinger (glitchworks.online)

## Quick Deploy

The app is just static files. Upload and done.

### Files to upload:
```
index.html      ← The entire app (single file)
manifest.json   ← PWA manifest (installability)
sw.js           ← Service worker (offline support)
og-image.svg    ← Social sharing preview image
```

### Hostinger File Manager / FTP

1. Log into Hostinger → **File Manager** (or use FTP)
2. Navigate to `public_html/`
3. Create a folder: `audio-shield/` (or whatever path you want)
4. Upload all 4 files into that folder
5. Visit `https://glitchworks.online/audio-shield/`

### If deploying to root domain:
Drop the files directly in `public_html/` instead.

## Important: MIME Types

Hostinger should handle these automatically, but if the service worker
doesn't register, you may need an `.htaccess` in the same directory:

```apache
# .htaccess (only if needed)
AddType application/manifest+json .json
AddType application/javascript .js
AddType image/svg+xml .svg

# Cache headers for PWA
<IfModule mod_headers.c>
  <FilesMatch "sw\.js$">
    Header set Cache-Control "no-cache, no-store, must-revalidate"
    Header set Service-Worker-Allowed "/"
  </FilesMatch>

  <FilesMatch "\.(html|css|js)$">
    Header set Cache-Control "public, max-age=3600"
  </FilesMatch>
</IfModule>

# HTTPS redirect (recommended for PWA)
<IfModule mod_rewrite.c>
  RewriteEngine On
  RewriteCond %{HTTPS} off
  RewriteRule ^(.*)$ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]
</IfModule>
```

## HTTPS Required

PWA features (install prompt, service worker, Web Audio) require HTTPS.
Hostinger provides free SSL via Let's Encrypt — make sure it's enabled:
**Hostinger Panel → SSL/TLS → Enable**

## Update the canonical URL

In `index.html`, update the canonical link to your actual URL:
```html
<link rel="canonical" href="https://glitchworks.online/audio-shield/">
```

## Update OG image URL

In `index.html`, update the og:image meta tag to the full URL:
```html
<meta property="og:image" content="https://glitchworks.online/audio-shield/og-image.svg">
```

## Testing PWA Install

1. Open in Chrome on Android
2. Wait ~30 seconds for the install prompt (Chrome has engagement heuristics)
3. Or tap the three-dot menu → "Install app" / "Add to Home Screen"
4. The app will appear on the home screen with the purple ♫ icon

## Performance Notes

- The entire app is ~50KB (single HTML). Loads instantly.
- Audio synthesis runs in the browser — zero server load.
- No analytics, no cookies, no tracking. Pure client-side.
- Works fully offline once the service worker caches the files.
