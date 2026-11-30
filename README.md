# My Chinese Learning Hub — Android v1.0

Android Studio project for an offline Chinese reading and vocabulary app.

## Included source content
- Imported from `HSK6_2024_校对润色版.docx` supplied in this conversation.
- 38 lesson headings were found in the source document: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 21, 22, 23, 24, 25, 27, 28, 29, 30, 31, 32, 33, 34, 36, 37, 39, 40.
- Original paragraph text is embedded in `app/src/main/assets/lessons.json` without rewriting it.
- The document has no lesson headings for 19, 26, 35 or 38; these were not invented.

## Offline features
- Lesson reader and local search
- Tap Chinese text to look up words
- Offline starter glossary with pinyin and English meanings
- Add/edit a translation when an entry is missing; custom entries persist on the phone
- Save vocabulary and practise flashcards
- Dark mode and adjustable reading font size
- No network permission is declared; the app does not need internet to read lessons or use the included glossary

## Build an APK
1. Open this folder in Android Studio (Giraffe or newer; Android Gradle Plugin 8.7.3).
2. Allow Android Studio to download the Android Gradle Plugin and Kotlin plugin during the initial project sync. Internet is required for this one-time build setup, not for using the installed app.
3. Choose **Build → Build Bundle(s) / APK(s) → Build APK(s)**.
4. Install `app/build/outputs/apk/debug/app-debug.apk` on your Android phone.

## Important dictionary limitation
The first build contains a curated starter glossary, not a complete Chinese dictionary. Unknown tapped words can be added manually and then remain available offline on that device. A full CC-CEDICT offline data pack is a planned upgrade. CC-CEDICT is maintained by MDBG / CC-CEDICT contributors and licensed CC BY-SA 4.0; attribution and share-alike terms must be followed if bundled. Source: https://www.mdbg.net/chinese/dictionary?page=cc-cedict

## Data privacy
The app is designed to work locally. It does not include analytics, ads, login, or cloud sync. LocalStorage data stays in the app's WebView storage and may be lost if the app's data is cleared or the app is uninstalled. Export/backup is a planned feature.
