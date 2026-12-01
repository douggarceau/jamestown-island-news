/* OneSignal push worker, scoped to /push/ so it never touches the site's own app worker (sw.js). Only used once data/push.json is switched on. */
importScripts("https://cdn.onesignal.com/sdks/web/v16/OneSignalSDK.sw.js");
