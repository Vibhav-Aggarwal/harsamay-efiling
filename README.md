# harsamay-efiling

**Semi-automated e-filing on HarSamay — the Haryana Police citizen portal** ([haryanapolice.gov.in](https://haryanapolice.gov.in)): online **Lost Property / Lost Article reports** (no police-station visit, instant reference number), with field-level flow docs and a human-in-the-loop Playwright driver.

> Working notes + tooling from a real filing (Aug 2026): a lost vehicle number-plate report, filed end-to-end online at 1 AM, reference number in ~10 minutes. Portals change without notice — read `docs/flows/` first. **Never file a false report; that is an offence.**

## What the portal offers (Citizen Services, OTP login)

Lost Property registration · complaint filing · **eFIR for stolen vehicles** · FIR download · character/police-clearance certificates · verification services · status search. This repo currently documents and automates the **Lost Property** wizard — the piece you need for a duplicate HSRP plate, a lost phone/document, an insurance claim, etc. Other flows welcome as PRs.

## Why this matters

A "police report" is the gating document for many follow-ups (duplicate HSRP plate, SIM reissue, insurance). Most people don't know Haryana issues these **online, instantly** — HarSamay's Lost Report reference (`1322…/YYYY`) is accepted by BookMyHSRP and insurers. The catch: the portal is a 2010-era ASP.NET maze with masked inputs, cascading postbacks and fragile sessions. This repo maps it.

## Gotchas (portal-verified 26-08-2026, extended 10-10-2026)

| Gotcha | Detail |
|---|---|
| OTP every login | Mobile + image captcha → OTP. Any server error page **kills the session** (`/SessionExpire`) → fresh OTP. |
| Menu tiles are postbacks | Firing `__doPostBack` by hand can 500 and kill your session — navigate by **direct URL** (`/Registration/LostPropertyRegistration/LostPropertyRegistration.aspx`). |
| Masked date/time inputs | Typing garbles them (`25/07/2026` → `20/26/0007`); set `.value` via JS + `change` event. |
| Cascading selects | Country→State→District→Police-Station each fire a postback — wait between; use real select actions, not synthetic JS. |
| Print immediately | The confirmation's Print link needs a live session; save the reference page as PDF the moment you see it. |
| Category for odd items | A number plate files under Property Category **OTHERS** with a free-text description. |
| **Description truncates at 200 chars** | Silently. No counter, no warning, no error — the text is just cut and saved short, and you find out when the PDF reaches its reader. Budget 200 characters, put the registration number first, and **read the saved value back**. |
| Rejections are invisible | Server-side errors arrive as injected `alert()` scripts, not page labels. Playwright auto-dismisses them, so a rejected form silently re-renders intact and looks like the click missed. Re-POST with `fetch` and grep the response for `alert('…')`. |
| Captcha dies on every postback | Including a postback that failed validation. Read the image immediately before submitting, never before an intervening postback. |
| Passwords are AES'd in-browser | `SubmitsEncry()` encrypts into the hidden `hidk1`/`hidk2` key pair before posting. A hand-built POST with a plaintext password always fails. |
| Limits aren't on a blank form | The wizard's later tabs don't exist in the DOM until earlier ones are saved. Read field limits off a *filed* report's view page instead. |
| Print ≠ PDF | The Print popup is an ASP.NET ReportViewer. The real signed PDF is behind its `Reserved.ReportViewerWebControl.axd?…&OpType=Export&Format=PDF` endpoint. |

Full wizard walkthrough with control IDs: [`docs/flows/harsamay-lost-report.md`](docs/flows/harsamay-lost-report.md).
Every field's accepted values, lengths and regexes: [`docs/flows/field-limits-and-validation.md`](docs/flows/field-limits-and-validation.md).

## The driver

`src/harsamay_efiling/driver.py` — a generic **file-command Playwright driver** (`type:`, `click:`, `select:`, `js:`, `shot`, `pdf:` … via `<tag>_cmd.txt`), built for captcha/OTP-gated wizards where a human (or an LLM) supplies the gated inputs and every screen is evidenced by a screenshot.

```bash
pip install playwright && playwright install chromium
python src/harsamay_efiling/driver.py "https://haryanapolice.gov.in/Citizen_login.aspx" - hp &
echo 'type:#ContentPlaceHolder1_cst_mobile_num:9999999999' > hp_cmd.txt
echo 'shot' > hp_cmd.txt   # → hp_live.png (read the captcha, send OTP, …)
```

Sibling repos: **[bookmyhsrp-kit](https://github.com/Vibhav-Aggarwal/bookmyhsrp-kit)** (what you file this report *for*) · **[vahan-ops](https://github.com/Vibhav-Aggarwal/vahan-ops)** (multi-portal challan/compliance audit).

## Legal

Automates filings on your own behalf with your own data, you present for captcha/OTP. MIT.
