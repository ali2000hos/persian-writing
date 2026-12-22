# Iranian market copy: claims, microcopy, operations

Use this for product pages, ads, offers, app UI, and notifications aimed at
Iranian customers. It adds a **claims check** and **local operational
microcopy** on top of `seo-copywriting.md` (SEO and copy craft) and
`neutral-documentation.md` (UI strings).

## 1. Workflow

1. **Read the brief.** Collect only the facts the user gave: product,
   audience, price, offer, deadline, channel, limits.
2. **Choose a voice.** If the user named none, detect the register
   (`writing-style.md` Part 1). If the audience is uncertain, offer two
   labelled variants and let the user pick; do not blend them.
3. **Draft for the placement.** A push notification, an SMS, a landing
   headline and a product card have different lengths and jobs. Write for the
   slot, not for "copy" in general.
4. **Run the claims check** (§2).
5. **Review** with `writing-style.md` Part 2 and
   `fa_lint.py --check --translationese`.

Keep **approved facts** (price, terms, guarantees) separate from **creative
choices** (hook, angle, wording). If a fact is missing, leave a visible
placeholder such as «[قیمت]» and say it is missing. Never fill it.

## 2. Claims check

Every claim in the draft must trace to something the user supplied. Check:

| Claim | Check |
|---|---|
| Price and unit | Amount and تومان/ریال both stated, matches the brief |
| Discount | The reference price and the discount basis are stated or the discount is omitted |
| Availability and stock | Only as the user said; no «موجودی محدود» without a source |
| Eligibility | Who can use it, first order only, region, minimum cart |
| Delivery | Time and area exactly as supplied; no «ارسال فوری» invented |
| Guarantee and returns | Duration and conditions kept together |
| Deadline | Exact date in the Solar Hijri calendar (`locale.md`) |
| Social proof | No made-up counts, ratings, or testimonials |
| Health, finance, legal | No guarantee of outcome; no regulated claim without the user's proof |

Remove invented urgency («فقط امروز», «آخرین فرصت») unless the user gave a
real deadline. Remove superlatives you cannot show («بهترین», «اولین»).
Keep limitations and prerequisites; they make the rest believable.

## 3. Operational microcopy (apply only when relevant)

Write each as a plain, short instruction. Do not decorate.

- **Payment.** Say the action and the amount: «پرداخت ۸۵۰ هزار تومان».
  Name the gateway only if the user did. On failure say what happened and
  what the user can do: «پرداخت انجام نشد. مبلغی از حساب شما کم نشده. دوباره <!-- fa-lint-ignore -->
  امتحان کنید.» Do not state a refund time you were not given.
- **OTP and verification SMS.** Put the code first, then the purpose and the
  warning, in one short text: «کد ورود شما: ۱۲۳۴۵۶. این کد را به کسی ندهید.»
  Keep the code in the form the app expects; Persian digits only if the input
  field accepts them (state this to the developer).
- **Phone and address forms.** Label the field, give one example: «شماره
  موبایل (مثلاً ۰۹۱۲۳۴۵۶۷۸۹)». Postal code is ten digits; do not invent a
  validation rule you were not given.
- **Fulfilment.** Delivery times, courier names, and tracking steps come
  from the user. Use calendar words the customer uses: «فردا», «پس‌فردا»,
  «تا ۳ روز کاری».
- **Seasonal and religious occasions.** Use occasion names correctly
  (نوروز، شب یلدا، ماه رمضان، محرم). Do not use a celebration for a day the
  user did not name, and keep a sober tone around mourning periods. When
  unsure whether an occasion fits the brand, ask.
- **Errors and empty states.** Say what happened, what to do next, in the
  user's address form. No blame, no jokes in payment or security errors.
- **Cookie, consent, terms.** Plain statements; never pre-tick a consent box
  in the copy you describe.

## 4. Persuasive copy shape

Per placement, keep one idea: the reader's outcome, one proof, one next step.

1. **Hook** names the reader's situation or the outcome, not the product.
2. **Body** gives the mechanism and one checkable detail.
3. **Proof** is a fact the user supplied (number, certificate, guarantee).
4. **Next step** is a single, concrete action: «سفارش بدهید», not «همین حالا
   از فرصت استثنایی استفاده کنید».

When the audience is uncertain and the user can test, offer two variants
that differ in **one** thing (hook or offer), so the result teaches
something.

## 5. Don'ts

- Do not invent price, discount, reviews, stock, deadline, or certification.
- Do not reuse an English slogan's wordplay if it does not work in Persian;
  rebuild the idea.
- Do not copy another brand's tagline or protected phrase.
- Do not write medical, legal, or investment promises.
