# Haryana Police (HarSamay) — online Lost Property report

URL: `https://haryanapolice.gov.in/Citizen_login.aspx` · Last verified: 26-08-2026

## Login
- Mobile → `#ContentPlaceHolder1_cst_mobile_num`; image captcha (digits) → `#ContentPlaceHolder1_cst_txtcaptchatext`; `Send OTP` → `#ContentPlaceHolder1_cst_btnSendOTP` ("OTP Sent to Your Mobile Number …").
- OTP → `#ContentPlaceHolder1_cst_otpfield`, login → `#ContentPlaceHolder1_cst_btnLoginWithOTP`. First-time users: `Signup` link on the same card.
- Any server error page (e.g. an invalid `__doPostBack`) **kills the session** → `/SessionExpire`, re-login with a fresh OTP.

## Navigation
Dashboard tile *Lost Property* is a menu postback; the direct URL works and is stabler:
`/Registration/LostPropertyRegistration/LostPropertyRegistration.aspx`
(Also: `SearchMostRecentLostProperty.aspx` to view/print past reports.)

## Wizard (3 steps, ASP.NET, ids trimmed to the leaf)
All controls live under the prefix `ContentPlaceHolder1_tbcLostPropertyMain_…`. Use **real** interactions for selects that trigger postbacks; where a select has no postback, JS `value` + `change` is fine.

**Step 1 — Complainant.** ID-proof radio (`rbtnfamilyiduid_2` = *No Family ID*), `txtFirstName`, `txtLastName`, `txtAge`, `ddlOccupation`, `ddlRelation` (Father/…/Self), `txtRelativeName`, `ddlGender` → `btnNxt`. Then address: `txtHouseNo/txtStreetName/txtColonyLocality`, cascading `ddlCountry` (INDIA) → `ddlState` → `ddlDistrict` → `ddlPoliceStation` (each fires a postback — wait between), `txtVillTownCity`, `txtPincode`, permanent-address radio `rdbPermanentY` copies fields → `btnNxtCmpl`.
**Step 2 — Property.** `ddlPropertyCategory` (for a number plate use **OTHERS**, value `0`) → reveals `ucOtherLostProperty_txtLostValue` + `…txtDescriptionOtherProperty` (put reg no, chassis, what was lost, when/where/why, surviving-plate laser code). `txtDateOfMissingProperty` (DD/MM/YYYY) and `txtTimeFromDateOccurrence` (HH:mm, 24h) are **masked** — typing garbles them; set `.value` via JS + `change`. `txtPlace` free text → `btnNxt2`.
**Step 3 — Submission.** Radio PHq / District Office / **Police Station**; "Do you know your Police Station?" **Yes** → `ddlDistrict` → `ddlPoliceStation` (postback each) → `#ContentPlaceHolder1_btnSubmit`.

## Result
Redirects to `LostMessage?num=…`: “Lost Property Registration Number Generated Successfully. Reference Number is **1322…/YYYY**”, with a `Print` postback link (`lnkClickHereToPrint`). Save the page as PDF immediately — the print link needs a live session.

The reference number is what BookMyHSRP wants as "FIR/LR No.".
