# Continuum + Liquid Glass navigation

Changes relative to upstream Continuum:

- `prismal/` — vendored Prismal liquid-glass library (OpenGL ES 2.0), Compose-only
  sources removed. Module `:prismal`, minSdk 29.
- `settings.gradle` — includes `:prismal`.
- `app/build.gradle` — minSdk 29 (Android 10), `abiFilters 'armeabi-v7a'` only,
  depends on `:prismal`.
- `AndroidManifest.xml` — requires OpenGL ES 2.0.
- `app_bar_main.xml` — floating glass tab bar (`liquid_nav_bar`), two glass buttons
  at the top right (search, profile), FAB floats above the bar.
- `NavigationWrapper.java` — mirrors the bottom app bar options into the glass tab bar
  (taps forward to the original option views, so all actions are unchanged).
  Lens selection slides between tabs; the original bottom bar is kept but not drawn.
- `MainActivity.java` — bottom bar always enabled on the main screen, glass buttons wired,
  insets for the glass bar and top buttons.
- `PrismalTabBar.kt` — tabs with an empty label hide the label (icon-only bar).

Build: `./gradlew :app:assembleDebug` (or assembleBeta / minifiedRelease).
