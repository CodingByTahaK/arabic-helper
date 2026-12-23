# UI Contract

One page, plain HTML/CSS/JS, no framework. Every label and message is shown in English and Arabic
side by side (FR-014). Arabic text displays right-to-left.

## Elements

| Element | Label (EN / AR) | Behaviour |
|---------|-----------------|-----------|
| Input box | "Arabic text" / «النص العربي» | Multi-line, `dir="rtl"`. Shows a live character count `n / 2,000`, highlighted when over the limit. Never changed by the app |
| Tip | "Tip: full sentences give better results than single words." / «نصيحة: الجمل الكاملة تعطي نتائج أفضل من الكلمات المفردة.» | One line under the input box |
| Add vowels button | "Add vowels" / «أضف التشكيل» | Sends the input to `POST /api/tashkil`. Disabled while a request is running |
| Result box | "With vowels" / «مع التشكيل» | Separate multi-line box, `dir="rtl"`, editable. Filled only on `status: ok` |
| Copy button | "Copy" / «نسخ» | Copies the result box's current text, including the user's edits. Shows a short "Copied" / «تم النسخ» confirmation |
| Message area | — | Shows the bilingual message for `empty`, `no_arabic`, `too_long` or `error`. Cleared on the next successful run |
| Note | — | One line under the result box: the model does not see marks you typed, so other vowels in the word may not fit them |

## Behaviour

- On `empty`, `no_arabic` or `too_long`, the result box is left as it was and the input is not
  touched.
- On `too_long`, the page may show the message before sending (from the live count), but the
  server response is the source of truth.
- The page loads no external fonts, scripts or styles, so it works offline.
- Larger Arabic font size in both boxes so marks are readable.
- Both boxes are about 5 lines tall and can be resized vertically, so the input, button and result
  box fit in a laptop browser window (about 650 px tall) without scrolling.
