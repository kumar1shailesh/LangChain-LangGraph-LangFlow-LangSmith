# Technical Support

## Login issues
1. Confirm caps lock is off and you are using the email you signed up with.
2. Use "Forgot password" — reset emails arrive within 2 minutes (check spam).
3. If you use SSO, your IT admin must enable the app in your identity provider.
4. Clear cookies for our domain or try an incognito window.

## App is slow or unresponsive
- Refresh the page (Ctrl+Shift+R / Cmd+Shift+R) to bypass cache.
- Check status.example.com for incidents.
- Disable browser extensions, especially ad blockers and privacy tools, which
  can break our WebSocket connections.
- On desktop apps, restart from the system tray icon — closing the window only
  hides it.

## Sync errors
Sync runs every 60 seconds in the background. If you see "sync failed":
1. Check your network — corporate proxies often block our sync endpoint.
2. Pull the latest version from the cloud (File → Pull from cloud) before
   pushing changes to avoid conflicts.
3. If conflicts persist, export a backup (File → Export) before retrying.

## API rate limits
- Free: 60 requests / minute
- Pro: 600 requests / minute
- Enterprise: 6000 requests / minute, burst to 12000

429 responses include `Retry-After` headers. Use exponential backoff. Bulk
endpoints (`/v1/bulk/*`) have separate, higher limits.

## Mobile push notifications not arriving
Enable notifications in OS settings AND inside the app (Settings → Notifications).
On iOS, Focus modes can silently suppress notifications even when enabled.
