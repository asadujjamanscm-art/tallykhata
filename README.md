# TallyKhata

## বাংলা

TallyKhata একটি স্বতন্ত্র Android অ্যাপ — ব্যবসার দৈনন্দিন হিসাব রাখার জন্য ট্যালি খাতা ও ক্যাশবক্স, একসঙ্গে।

### বৈশিষ্ট্য

- **ট্যালি** — প্রতিটি ব্যক্তির দিলাম / পেলাম হিসাব, পূর্বের বাকি থেকে বর্তমান বাকি পর্যন্ত পরিষ্কার হিসাব, তাগাদা (বাকি আদায়ের তালিকা)।
- **ক্যাশবক্স** — আজকের বেচা, বর্তমান ক্যাশ, আজ পেলাম / দিলাম, ক্যাটাগরি অনুযায়ী ক্যাশ ঢুকেছে / বেরিয়েছে, ক্যাশ মিলাই।
- **সিঙ্ক** — নিজের মোবাইল নম্বর দিয়ে অ্যাকাউন্ট খুলে লগইন করলে হিসাব ক্লাউডে সিঙ্ক থাকে; ডেটা হারানোর ভয় থাকে না। একই অ্যাকাউন্টে লগইন করলে আগের হিসাব ফিরে আসে।
- **সাইনআপে ইমেইল যাচাই** — সাইনআপের সময় রিকভারি ইমেইলে ৬ সংখ্যার কোড যায়; কোড দিয়ে ইমেইল যাচাই না করলে অ্যাকাউন্ট তৈরি হয় না। পরে Settings থেকে রিকভারি ইমেইল বদলাতেও একইভাবে কোড যাচাই লাগে।
- **PIN** — অ্যাপে ঐচ্ছিক PIN লক; অ্যাকাউন্টের পাসওয়ার্ড দিয়ে PIN রিসেট করা যায়।
- **পাসওয়ার্ড রিকভারি** — পাসওয়ার্ড ভুলে গেলে রিকভারি ইমেইলে লিংক যাবে; লিংকে চাপ দিয়ে নতুন পাসওয়ার্ড বসিয়ে অ্যাপে লগইন করুন। রিকভারি ইমেইল ফাঁকা রাখলে লিংক সাইনআপের ইমেইলে যাবে।
- **লগআউট** — Settings-এর একদম উপরে অ্যাকাউন্ট কার্ডে বড় লগআউট বোতাম; লগআউটে ফোনের হিসাব মুছে না, শুধু সিঙ্ক বন্ধ থাকে।
- **রিপোর্ট** — ব্যক্তির হিসাবের রিপোর্ট ও ক্যাশ রিপোর্ট শেয়ার / এক্সপোর্ট করা যায়।
- বাংলা ও English — দুই ভাষাতেই ব্যবহার করা যায় (Settings থেকে বেছে নিন)।

### ডাউনলোড

সর্বশেষ সংস্করণ ডাউনলোড করুন:

- **সব রিলিজ:** https://github.com/asadujjamanscm-art/tallykhata/releases/latest
- **v1.6 সরাসরি APK:** https://github.com/asadujjamanscm-art/tallykhata/releases/download/v1.6/tallykhata-v1.6.apk

| ফাইল | আকার | SHA-256 |
| --- | --- | --- |
| `tallykhata-v1.6.apk` | 4,805,155 bytes (প্রায় 4.5 MB) | `8813857af0e2bcde7e67d9085b6488c93cfa21ce68b712b638b64d44927f5971` |

প্যাকেজ: `com.salamtraders.tallykhata` · সংস্করণ 1.6 (versionCode 7)

### ইনস্টল করার নিয়ম

1. উপরের লিংক থেকে `tallykhata-v1.6.apk` ডাউনলোড করুন।
2. ডাউনলোড করা ফাইলে ট্যাপ করুন।
3. Android "unknown apps" / অজানা অ্যাপ ইনস্টলের অনুমতি চাইলে, যে অ্যাপ দিয়ে ডাউনলোড করেছেন (যেমন Chrome বা Files) সেটির জন্য অনুমতি দিন (**Allow from this source**), তারপর আবার ইনস্টল করুন।
4. ইনস্টল শেষ হলে TallyKhata খুলুন।

### প্রথম ব্যবহার

- এই অ্যাপটি আলাদা অ্যাপ হিসেবে ইনস্টল হয় এবং **একদম নতুন (fresh) ডেটা** দিয়ে শুরু হয়।
- আগে থেকে খাতা অ্যাকাউন্ট থাকলে **একই অ্যাকাউন্টে লগইন** করুন — সিঙ্ক থেকে আগের হিসাব নেমে আসবে।
- অ্যাকাউন্ট না থাকলে নিজের মোবাইল নম্বর দিয়ে নতুন অ্যাকাউন্ট খুলুন, ব্যবসার নাম সেট করুন, তারপর হিসাব শুরু করুন।

### সোর্স কোড সম্পর্কে

এই রিপোজিটরিতে অ্যাপের টেক্সট সোর্স আছে: `khata/index.html`, `docs/recovery.html` (পাসওয়ার্ড রিকভারি পেজ), `theme.js`, `MainActivity.java`, `build_tallykhata.py`, `BUILD-NOTES.md` এবং `vendor/jspdf.umd.min.js`।

- ফন্ট (Inter, Noto Sans Bengali, Great Vibes) বাইনারি ফাইল বলে এখানে রাখা হয়নি; এগুলো SIL Open Font License-এর অধীনে প্রকাশিত ফন্ট এবং APK-র ভেতরে আছে।
- সোর্সে Supabase-এর **anon (public client) key** আছে — এটি অ্যাপের সঙ্গে প্রকাশ্যে যাওয়া স্বাভাবিক ক্লায়েন্ট key; ডেটার সুরক্ষা দেয় সার্ভারের row-level security। কোনো গোপন key, সাইনিং key বা পাসওয়ার্ড এই রিপোজিটরিতে নেই।
- APK কীভাবে তৈরি হয়েছে তার বিস্তারিত: [`BUILD-NOTES.md`](BUILD-NOTES.md)

---

## English

TallyKhata is a standalone Android app for everyday business bookkeeping — a tally ledger and a cashbox in one app.

### Features

- **Tally** — per-person paid / received entries, from previous balance to current balance, with a dues (reminder) list.
- **Cashbox** — today's sales, current cash, received / paid today, category-wise cash in and out, and cash reconciliation.
- **Sync** — sign up with your own mobile number and your ledger syncs to the cloud, so data is not lost. Logging in with the same account restores your existing ledger.
- **Email verification at signup** — a 6-digit code is emailed to the recovery email during signup; the account is created only after the code is verified. Changing the recovery email in Settings needs the same code verification.
- **PIN** — optional PIN lock for the app; the PIN can be reset with your account password.
- **Password recovery** — if you forget your password, a link is emailed to your recovery email; tap it to set a new password, then log in in the app. Leave the recovery email blank and the link goes to the email from signup.
- **Log out** — a big Log out button on the account card at the top of Settings; logging out keeps the ledger on the phone and only pauses sync.
- **Reports** — person ledger reports and cash reports can be shared and exported.
- Available in Bangla and English (choose in Settings).

### Download

Get the latest release:

- **All releases:** https://github.com/asadujjamanscm-art/tallykhata/releases/latest
- **v1.6 direct APK:** https://github.com/asadujjamanscm-art/tallykhata/releases/download/v1.6/tallykhata-v1.6.apk

| File | Size | SHA-256 |
| --- | --- | --- |
| `tallykhata-v1.6.apk` | 4,805,155 bytes (about 4.5 MB) | `8813857af0e2bcde7e67d9085b6488c93cfa21ce68b712b638b64d44927f5971` |

Package: `com.salamtraders.tallykhata` · Version 1.3 (versionCode 4)

### How to install

1. Download `tallykhata-v1.6.apk` from the link above.
2. Tap the downloaded file.
3. If Android asks about installing unknown apps, allow it for the app you downloaded with (for example Chrome or Files) — **Allow from this source** — then install again.
4. Open TallyKhata when installation finishes.

### First use

- This app installs as its own app and starts with **completely fresh data**.
- If you already have a khata account, **log in with the same account** — your existing ledger will sync down.
- If you do not have an account, sign up with your own mobile number, set your business name, and start entering your ledger.

### About the source code

This repository contains the app's text source: `khata/index.html`, `docs/recovery.html` (the password recovery page), `theme.js`, `MainActivity.java`, `build_tallykhata.py`, `BUILD-NOTES.md`, and `vendor/jspdf.umd.min.js`.

- The fonts (Inter, Noto Sans Bengali, Great Vibes) are binary files, so they are not stored here; they are SIL Open Font License fonts and are included inside the APK.
- The source contains the Supabase **anon (public client) key** — the normal publishable client key that ships with the app; data protection comes from row-level security on the server. No secret keys, signing keys, or passwords are in this repository.
- How the APK was built: [`BUILD-NOTES.md`](BUILD-NOTES.md)
