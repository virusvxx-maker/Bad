# How to publish a new APK (no coding needed)

1. Open this folder (`upload`) on GitHub.
2. **Add file -> Upload files** and drop your new `app-debug.apk` here. Keep only ONE .apk.
3. **Add file -> Create new file**, name it `release.txt` and write:

       64
       New home screen
       Fixed a bug
       Faster loading

   Line 1 = version number. Every line after it = one "What's new" point.
4. Press **Commit changes**.

In about a minute the site is updated: new APK, version, size, date and "What's new".
Check progress in the **Actions** tab (green tick = done). Both files in this folder are removed automatically after publishing.

Note: GitHub's browser upload accepts files up to 25 MB.

Tip: do not use a semicolon (;) inside a line - each line becomes one point.
