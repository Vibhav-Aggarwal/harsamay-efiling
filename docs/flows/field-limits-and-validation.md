# HarSamay — field limits & validation rules

Portal: `haryanapolice.gov.in` · Lost Property Registration · **verified 10-10-2026**

> **Read this before you write a description.** The single most expensive rule on this portal is
> undocumented and silent — see [The 200-character trap](#the-200-character-trap).

## How these were obtained

The registration form is a **wizard**: the later tabs do not exist in the DOM until the earlier ones
are saved. You therefore **cannot** read the limits off a blank form — enumerating inputs on a fresh
`LostPropertyRegistration.aspx` returns only the ~10 controls of step 1.

The table below was read off a **filed report's view page**
(`SearchViewLostPropertyDetails.aspx?LostPropertyRegNum=<base64 of the number>`), which renders every
tab's controls at once, cross-checked against the live `Page_Validators` array:

```js
// run in the page console / via the driver's js: command
const V = {};
for (const v of Page_Validators) {
  const c = v.controltovalidate; if (!c) continue;
  (V[c] = V[c] || []).push((v.validationexpression ? "regex=" + v.validationexpression + " | " : "")
                           + (v.errormessage || v.innerText || "").trim());
}
[...document.querySelectorAll("input[type=text],textarea")].map(e =>
  [e.id.split("_").pop(), e.getAttribute("maxlength") || "-", (V[e.id] || []).join(" ;; ")].join(" ~ ")
).join("\n");
```

## Complainant

| Field | `maxlength` | Rule |
|---|---|---|
| `txtfamilyid` | 12 | only when the **Family ID** radio is chosen; *No Family ID* removes the field |
| `txtFirstName` | 30 | **required**, min 2 chars (`.{2}.*`) |
| `txtMiddleName` | 30 | min 2 chars if filled |
| `txtLastName` | 30 | **required**, min 2 chars |
| `txtAge` | 3 | may not start with `0` (`[^0]\d{0,9}`); max 150 |
| `txtRelativeName` | 30 | **required**, min 2 chars |
| `ddlRelation`, `ddlGender` | select | **required** |
| `ddlOccupation` | select | optional |

## Address — present and permanent

Permanent-address controls are the same ids with a `P` prefix (`txtHouseNo` → `txtPHouseNo`).

| Field | `maxlength` | Rule |
|---|---|---|
| `txtHouseNo` / `txtPHouseNo` | 10 | min 2 chars |
| `txtStreetName` / `txtPStreetName` | 30 | min 2 chars |
| `txtColonyLocality` / `txtPColonyLocality` | 30 | min 3 chars |
| `txtVillTownCity` / `txtPVillTownCity` | 30 | **required**, min 3 chars (`.{3,30}`) |
| `txtTehsilBlock` / `txtPTehsilBlock` | 30 | min 3 chars |
| `txtPincode` / `txtPPincode` | 6 | exactly 6 chars, may not start with `0` |
| `ddlCountry` → `ddlState` → `ddlDistrict` → `ddlPoliceStation` | select | cascading postbacks — set one at a time and wait |

## Property

| Field | `maxlength` | Rule |
|---|---|---|
| `ddlPropertyCategory` | select | **required**; a number plate goes under **OTHERS** |
| `txtDateOfMissingProperty` | — | **required**, `DD/MM/YYYY`, masked input |
| `txtTimeFromDateOccurrence` | — | `HH:MM`, 24-hour, masked input |
| `txtPlace` | *no attribute* | **required**; 46 chars accepted in practice, true cap unverified |
| `txtLostValue` | 15 | **required** |
| `txtRecoveredValue` | 7 | optional |
| **`txtDescriptionOtherProperty`** | **200 (enforced, no attribute)** | **required**, min 10 chars — see below |
| `txtDescription` (attachment caption) | 100 | the only field with a visible counter |

## The 200-character trap

`txtDescriptionOtherProperty` **silently truncates at exactly 200 characters.** There is no
`maxlength` attribute on the view page, no character counter, no warning and no error — the text is
simply cut and the short version is saved. The generated PDF then shows the stump, and the first time
you notice is when whoever you sent it to reads it.

Measured on a real filing: the stored value is exactly **200** characters, ending mid-word inside
"Engine" — the engine number, the plate's laser code and the circumstances of the loss never made it
into the record, even though all of it was typed in.

```js
// after filing, always read the saved value back
document.querySelector("[id$=_txtDescriptionOtherProperty]").value.length   // → 200 means truncated
```

Consequences for how you write the description:

- **Budget 200 characters.** Not "about 200" — 200.
- **Put the identifier that matters first.** For a vehicle, the registration number goes near the
  front; whoever asked for this report is looking for exactly that one string.
- Drop what the form already records elsewhere. Date, time and place have their own fields and are
  printed on the report, so repeating them in the description just eats the budget.
- **Read the saved value back before quoting the report to anyone.** Quote what is actually stored,
  not what you typed.

A workable 200-char shape for a lost number plate:

```
Front HSRP and windshield registration sticker of vehicle HR01AB1234 (make/model, Chassis <no>,
Engine <no>) lost in a road accident. Required for issue of a duplicate HSRP.
```

## Allowed characters

**There is no special-character blacklist.** Unlike `rtiharyana.gov.in` — which rejects a long list
of words and punctuation — HarSamay ships no forbidden-character filter; the only input-level script
on the page disables right-click. Parentheses, commas, full stops, hyphens, slashes, colons and
digits all submit and store correctly.

The only content rules are the per-field regexes above: minimum lengths, the leading-zero bans on age
and pincode, and the 10-character minimum on the description.

## Masked inputs

Date and time fields insert their own separators as you type. Sending the separators as keystrokes
garbles the value — `28/08/1994` lands as `19/94/0008`.

- **Type digits only** (`28081994`) with real keystrokes, or
- set `.value` via JS and dispatch `change`.

Both work; whichever you use, read the field back. The same page's non-masked fields sometimes reject
a JS-assigned value on the next postback, so for anything load-bearing prefer real keystrokes and
verify.

## Why a rejected form looks like nothing happened

When the server rejects a submission, the reason usually arrives as an **injected `alert()` script**,
not as a label on the page. Playwright auto-dismisses dialogs, so an automated submit just re-renders
the form with every value intact, no message anywhere, and nothing in `Page_Validators` marked
invalid. It looks like the click did not land.

To read the real reason, re-post the form with `fetch` from page JS and grep the response:

```js
const f = document.forms[0], p = new URLSearchParams();
f.querySelectorAll("input,select,textarea").forEach(e => {
  const t = (e.type || "").toLowerCase();
  if (!e.name || t === "submit" || t === "image" || t === "button") return;
  if ((t === "checkbox" || t === "radio") && !e.checked) return;
  p.set(e.name, e.value || "");
});
p.set("<submitButtonName>", "Submit");
const html = await (await fetch(location.href, { method: "POST", body: p })).text();
(html.match(/alert\([^)]{0,250}\)/g) || []).join(" | ");
```

Two things to know before you trust that response:

- **Client-side validation also runs server-side.** A hand-built POST skips the browser validators,
  so the server may reject on a *different* field than the one you are chasing.
- **Passwords are AES-encrypted in the browser** by `SubmitsEncry()` using the hidden `hidk1`/`hidk2`
  key fields before being posted. A POST carrying a plaintext password always fails. Call the page's
  own `Encrypt()` first, or click the real button.

## Captcha lifetime

**Every postback regenerates the captcha**, including a postback that failed validation. Read the
image immediately before submitting; a value read before any intervening postback is already stale,
and the resubmit fails for a reason the page never states.
