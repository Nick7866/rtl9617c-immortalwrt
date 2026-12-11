# luci-app-easytier-pro (prebuilt)

This package wraps the prebuilt `luci-app-easytier-pro-0.1.0-r1.apk` that was
installed on the router, so the LuCI app is present in every freshly compiled
firmware image.

Contents:

- LuCI app files extracted from `luci-app-easytier-pro-0.1.0-r1.apk`
  (package metadata under `lib/apk/` intentionally omitted; the OpenWrt build
  system generates its own package database entry).
- EasyTier runtime binaries copied from the router:
  - `/usr/lib/easytier-pro/easytier-core` (2.6.4-8428a89d)
  - `/usr/lib/easytier-pro/easytier-cli` (2.6.4-8428a89d)

The app normally downloads the runtime from its console at first start. Baking
the binaries in avoids that download and keeps the app usable right after a
flash, even without Internet access to the console.

License: Apache-2.0 (EasyTier and the LuCI app).
