# TallyKhata standalone APK — build notes

`tallykhata-v1.0.apk` (package `com.salamtraders.tallykhata`, versionName
1.0, versionCode 1) is the TallyKhata tool from Business Tools v2.56
(vc68) packaged as its own app. Business Tools itself is untouched.
The khata code is byte-identical to v2.56 (`khata/index.html` here,
SHA-256 `5298c872…a317`): ট্যালি|ক্যাশবক্স, Supabase sync, PIN, reports,
fresh-start — all as-is. It installs beside Business Tools with its own
fresh data (separate package / WebView storage); signing in with the
same khata account syncs from the same Supabase project and
`khata_app_snapshots` table.

## How it was packaged (manual packaging, disclosed)

Gradle's daemon is blocked in this environment, so the APK was derived
from the verified `business-tools-v2.56.apk` by `build_tallykhata.py`
in this folder, then zipaligned and signed with the real `apksigner`
(build-tools 35.0.0, JDK 21) using the same pinned keystore/certificate
as Business Tools (cert SHA-256 `ed80ddad…cbd47c`, v2+v3 schemes).
No signature was hand-rolled. Keystore passwords are passed to the
script through environment variables and are not in this folder; there
are no keys, PINs or signing material here.

Entry-by-entry vs v2.56 (498 entries → 483): 428 kept byte-identical,
15 dropped, 55 replaced, 0 added. Compression type of every kept entry
is unchanged.

Dropped (15): the other ten tools' web assets
(`b2b/ cash/ dso/ history/ incentive/ kyc/ performance/ qr/ salam/
upay/`) and `vendor/html2canvas.min.js` + `vendor/jsqr.min.js`, which
khata never loads.

Replaced (55):

- `AndroidManifest.xml` (binary XML string-pool + attribute patch):
  package → `com.salamtraders.tallykhata`, versionCode 68 → 1,
  versionName 2.56 → 1.0, FileProvider / androidx-startup /
  dynamic-receiver authorities re-based to the new package,
  `MANAGE_EXTERNAL_STORAGE` permission removed (khata has no Downloads
  auto-detect; exports/backup go through MediaStore),
  `debuggable` true → false. The launcher activity class name stays
  `com.salamtraders.cashkyc.MainActivity` — that is the real class in
  the dex, and an activity class may live outside the app package.
- `resources.arsc`: package name, app label "Business Tools" →
  "TallyKhata", `package_name`/`custom_url_scheme` strings re-based.
  Resource IDs unchanged.
- `classes10.dex`: only `MainActivity` (+ its back callback), recompiled
  with javac + d8 against compile-time stubs (stubs not dexed; runtime
  resolves the real Capacitor/AndroidX classes from the other dexes,
  which are byte-identical). Source: `MainActivity.java` here. Change:
  Android back walks WebView history through inner khata screens to the
  root, and one back press at the root exits/minimizes the app — no
  dashboard to return to and no Business Tools double-back toast.
- `assets/public/index.html`: dashboard replaced by a
  `location.replace('./khata/index.html')` shim, so the app opens
  directly into TallyKhata and the shim leaves no history entry for
  back to loop into. (Khata's own in-app back arrow at the root still
  points at `../index.html`, which now just re-enters khata home.)
- `assets/capacitor.config.json`: `appId`/`appName` updated; plugin
  config otherwise identical.
- Launcher icons (ldpi–xxxhdpi legacy + round + adaptive
  foreground/background, same file names/sizes, adaptive XML unchanged)
  and all splash images: regenerated lavender/indigo ledger with
  red দিলাম / green পেলাম tally marks.

Everything else — all other dexes, Capacitor/native-bridge, plugins
(Filesystem, Share, StatusBar, MediaStoreSave), `theme.js`,
`native-export.js`, jsPDF and the four fonts — is byte-identical to
v2.56. `theme.js` still contains the words "Business Tools" in a code
comment and its localStorage key name; on a fresh install that has no
visible effect and it was left untouched to keep the asset identical.

## This folder

- `khata/index.html` — the exact khata source shipped in the APK.
- `vendor/` — GreatVibes.ttf, Inter-Regular/Bold.woff2,
  NotoSansBengali-Regular/Bold.woff2, jspdf.umd.min.js (byte-identical
  to the APK assets). No font license files exist in the project to
  copy; Inter, Noto Sans Bengali and Great Vibes are SIL Open Font
  License fonts.
- `theme.js`, `MainActivity.java`, `build_tallykhata.py`, this file.

## Secrets check

Scanned: no `service_role` key, no `sb_secret_` key, no private keys,
no keystore, no PIN. `khata/index.html` contains the Supabase **anon**
(public client) key — its JWT `role` claim is `anon` — plus the project
URL; that is the normal publishable client key the app ships with, and
row-level security on `khata_app_snapshots` is what protects the data.

## Verified locally

- `aapt2 dump badging`: package `com.salamtraders.tallykhata`,
  versionCode 1, versionName 1.0, label `TallyKhata`, launchable
  activity set, only INTERNET + dynamic-receiver permissions,
  minSdk 24 / targetSdk 36, adaptive icon at all densities.
- `apksigner verify`: verifies, v2+v3, cert SHA-256
  `ed80ddadb08f9e14418671af6cb5b749bd37dfd54c06ae864f9bcd7214cbd47c`
  (same as Business Tools v2.56).
- `zipalign -c 4`: successful.
- Khata asset in APK == `src/khata/index.html` (hash above); fonts,
  jsPDF, theme.js, native-export.js identical to v2.56.
- `node tests/khata.test.js`: 420 checks, 0 failures.
- Icon/splash previews rendered and inspected.

## Not verified (needs the phone)

Install beside Business Tools, first-open straight into TallyKhata,
fresh-start/signup or login with the existing khata account and sync
pull, one back press at khata root exiting, inner-screen back, entry /
export to Downloads / WhatsApp share, status-bar look. None of this was
tested on a device.

## v1.1 (versionCode 2)

Derived from Business Tools v2.57 (vc69) the same way. Changes vs
v1.0: khata code adds login on the first-use setup screen
("আগে অ্যাকাউন্ট আছে? লগইন করি" → cloud login → হিসাব downloads,
setup skipped); entry shim sets a `tallykhataStandalone`
sessionStorage flag so the header back arrow hides at root/setup
(no shim loop; Android back exits); launcher icon/splash redrawn
bold and perfectly centred in the adaptive safe zone (big ৳ +
thick red/green tally bars). APK `tallykhata-v1.1.apk`,
4,759,900 bytes, SHA-256
`6165e01bd577f48dfaa166a164138aeb753bf65e7e943c4db7ee451dd9b5ed5c`,
same pinned certificate, apksigner v2+v3 verifies, zipalign pass.

## v1.2 (versionCode 3)

Derived from Business Tools v2.58 (vc70) the same way. Changes vs
v1.1: prominent logout — account card at the top of Settings (phone
number, sync status, big লগআউট / Log out button) plus the cloud-sync
panel button, both opening a confirm sheet (local হিসাব stays on the
phone, sync pauses, log in again anytime); the sync pill tap now
opens Settings instead of syncing (Sync now remains in the panel).
Password recovery: the OTP request carries
`options.email_redirect_to` pointing at this repository, and the
forgot-password sheet says the code arrives by email and is entered
in the app. Launcher icon/splash optically centred: the indigo spine
blends into the background, so the artwork shifts left by
(spine-off)/2 and the dominant white page is centred in the circle
(measured white-page centre x=256/512 in legacy, adaptive and
launcher-circle renders); foreground/legacy ledger slightly smaller
so circle masking does not clip it. APK `tallykhata-v1.2.apk`,
4,759,900 bytes, SHA-256
`3ad6d5e13781b69f7a496ee891ae3679a6846c9faae9fe813dfead3104eead8a`,
same pinned certificate, apksigner v2+v3 verifies, zipalign pass.
Entry diff vs v1.1: AndroidManifest.xml, khata asset, launcher icons
and splash images only.

## v1.3 (versionCode 4)

Derived from Business Tools v2.59 (vc71) the same way. Changes vs
v1.2: password recovery fixed and redesigned link-based. Root cause
of the old bug: a blank (optional) recovery email wrongly showed
the bad-mobile-number error. Now mobile and email errors are
separate; blank email sends a recovery LINK to the email registered
at signup (server lookup in the `khata-signup` edge function, only a
masked hint returned, typed email must match the registered one,
clear BN+EN errors for invalid email / no recovery email /
mismatch / rate limit). The link opens `docs/recovery.html` (GitHub
Pages), which reads the token from the URL hash and sets the new
password through the edge function (`resetWithRecoveryToken`), then
says to log in in the app. No code to type. APK
`tallykhata-v1.3.apk`, 4,759,900 bytes, SHA-256
`28c1ce5d0ee9c37cd516a411ada135829d0979da894ccacd89f592940aedc960`,
same pinned certificate, apksigner v2+v3 verifies, zipalign pass.
Entry diff vs v1.2: AndroidManifest.xml and khata asset only.

## v1.4 (versionCode 5)

Derived from Business Tools v2.60 (vc72) the same way. Changes vs
v1.3: signup email verification. The recovery email is now REQUIRED
at signup; a 6-digit code is emailed to it (Supabase custom SMTP via
Mailjet) and the account is created only after the code is verified
in the app (premium 6-box code entry, 60s resend cooldown, wrong /
expired code errors BN+EN). Server side: `khata-signup` edge
function v4 — `sendSignupCode` emails the code with no account
created, `verifySignupCode` proves the code and only then creates
the account with `recovery_email_verified: true`; the legacy
unverified `signup` action is refused (`email_not_verified`), so
older builds can no longer create unverified accounts (existing
accounts and login are unchanged). Logged-in users can also change
their recovery email in Settings, with the same code verification
(`sendRecoveryChangeCode` / `updateRecoveryEmail`, session token
must match the account). APK `tallykhata-v1.4.apk`, 4,759,900 bytes,
SHA-256
`643c9223bd020183b6f10c5bb59451e4c5fd7a2f3820fd982ebbfd65d31c0d6f`,
same pinned certificate, apksigner v2+v3 verifies, zipalign pass.
Entry diff vs v1.3: AndroidManifest.xml and khata asset only.
Tests: 465 khata checks, 0 failures; edge-function mock 13/13;
live edge test (throwaway number, example.com email): legacy signup
refused, invalid email rejected, code sent, wrong code rejected,
no khata account created, test OTP user deleted and verified gone.
Correct-code delivery to a real inbox still needs an on-device test.

## v1.5 (versionCode 6)

Derived from Business Tools v2.61 (vc73) the same way. Changes vs
v1.4: professional minimal first run. Welcome screen first
(TallyKhata identity, বাংলা|English toggle): "নতুন অ্যাকাউন্ট খুলি /
Create account" primary, "আগে অ্যাকাউন্ট আছে? লগইন করি" secondary,
"অ্যাকাউন্ট ছাড়া শুরু করি / Start without an account" tertiary.
Signup requires প্রতিষ্ঠানের নাম (institution/business name, must),
ফোন নম্বর (one phone field serves account login + business
contact), ইমেইল ঠিকানা (recovery email, 6-digit code verified)
and password (show/hide, length hint) — nothing else; inline
BN/EN validation, loading state on submit, resend cooldown in the
code sheet. After signup the name + phone are saved and the app
opens straight to home. Local start asks only business name +
phone, both required, with a back button to welcome. Optional
profile fields (owner name, business type, NID, business age,
address) no longer appear on the first-run path; they remain in
Settings. APK `tallykhata-v1.5.apk`, 4,763,996 bytes, SHA-256
`763412d052a807957dc65454f31c737a15fc56dd8f36967c3d5e8ae960be6094`,
same pinned certificate, apksigner v2+v3 verifies, zipalign pass.
Entry diff vs v1.4: AndroidManifest.xml and khata asset only
(481/483 byte-identical). Business Tools v2.61: 5,367,281 bytes,
SHA-256
`7a1b36cd2f8929005af5d410234012ba1808e8299cd3d2e8f0364a9a184391e2`,
entry diff vs v2.60 manifest + khata asset only (496/498
byte-identical, other 10 tools untouched). Tests: 477 khata
checks, 0 failures; theme/bank-tools/export-naming ALL PASS.
Code-email phone check: `khata-signup` edge function v5 stamps
`signup_phone` + `institution_name` into the OTP shell user's
user_metadata (app sends institution with sendSignupCode; recovery
-email change stamps the account phone), so the Magic link /
Confirm signup templates can show "সাইনআপের ফোন নম্বর /
Signup phone number: {{ .Data.signup_phone }}" in the email body.
Verified live with a throwaway example.com address: function
returned ok, SQL showed signup_phone + institution_name on the
shell user, test user deleted. Template body lines are added in
the Supabase dashboard (browser step).

## v1.6 (versionCode 7) / Business Tools v2.62 (versionCode 74)

Urgent fix from on-device test 2026-12-26: the project mints
8-digit email OTPs (mailer_otp_length), while the app code sheet
had 6 boxes and the edge function only accepted 6 digits, so the
real signup code could not be entered. Code sheet now has 8 boxes,
accepts 6-8 digits (paste spreads), and all BN/EN text no longer
claims a digit count. Edge function khata-signup v6 accepts 6-8
digit codes and creates the OTP shell user CONFIRMED with
signup_phone/institution_name already stamped, so the only code
mail is the magic-link template rendered after the metadata exists
(previously the unconfirmed shell fired the Confirm-signup mail at
creation and the phone/institution lines did not appear).
APKs: tallykhata-v1.6.apk 4,805,155 bytes SHA-256
8813857af0e2bcde7e67d9085b6488c93cfa21ce68b712b638b64d44927f5971;
business-tools-v2.62.apk 5,408,440 bytes SHA-256
b51e23552f9dd6e5fba34e91a5d52865c30e0aa29a7e0078f654b9994d0d9c59.
Same pinned certificate, apksigner v2+v3 verifies, zipalign pass,
entry diff vs previous manifest + khata asset only. Tests: 478
khata checks, 0 failures. Live edge test (throwaway example.com):
sendSignupCode ok, shell confirmed with signup_phone +
institution_name, no khata account created, test user deleted.
