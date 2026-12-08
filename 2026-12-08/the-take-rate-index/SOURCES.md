# Sources

All audited figures are company-reported, from earnings releases or SEC
filings. Fee-schedule figures are from the companies' own published
pricing pages, read in December 2026. Every derived number in the README
is recomputed from `data/*.csv` by `src/analyze.py`.

## Audited FY2024 figures (gross volume and revenue)

- **Uber**: Q4 and Full Year 2024 results, investor.uber.com, Feb 5 2025.
  Gross Bookings $162,773M, revenue $43,978M. Mobility Gross Bookings
  $83,024M (stockanalysis.com segment series, sourced from the 10-K;
  quarterly values sum to $83.024B), Mobility revenue $25,090M
  (Investopedia summary of the FY2024 10-K). Q4 Mobility revenue margin
  30.3% (Q4 2023: 28.7%) from the same release.
- **Lyft**: Q4 and Full Year 2024 results, investor.lyft.com, Feb 11 2025.
  Gross Bookings $16,099.4M, revenue $5,786M. FY2025: gross bookings
  $18.5B, revenue $6.3B (company-reported, via earnings coverage).
  2016-2018 take rates (18.0%, 23.1%, 26.8%) from the S-1 "revenue as
  a percentage of bookings" disclosure, via Motley Fool coverage of the
  filing. FY2019 revenue $3.6B from the Q4 2019 release.
- **DoorDash**: FY2024 shareholder letter / 10-K (SEC), Feb 2025.
  Marketplace GOV $80,231M, revenue $10,722M, orders 2,583M, merchant
  sales "nearly $60 billion", Dasher earnings "over $18 billion".
  2022 GOV $53.4B (company-reported); 2022 revenue $6.58B (FY2022 10-K).
- **Instacart (Maplebear)**: Q4 2024 shareholder letter (SEC 8-K).
  GTV $33,461M, revenue $3,378M (transaction revenue $2.3B, advertising
  and other $1.1B).
- **Airbnb**: Q4 2024 shareholder letter. GBV $81,784M, revenue
  $11,102M. 2021-2025 GBV and revenue series from shareholder letters.
- **Booking Holdings**: Q4 2024 earnings release (SEC). Gross bookings
  $165.6B, revenue $23,739M.
- **Etsy**: Q4 and Full Year 2024 results (SEC 8-K), Feb 19 2025.
  Consolidated GMS $12,586.952M, revenue $2,808.332M, take rate 22.3%
  as stated. 2021-2025 GMS, revenue and take-rate series from 10-K
  filings, via Deploi's platform take-rate dataset and Etsy teardowns.
- **eBay**: Q4 and Full Year 2024 results, Feb 26 2025. GMV $74,667M,
  revenue $10,283M, take rate 13.77% as stated. 2019-2025 GMV, revenue
  and take-rate series from 10-K filings.
- **Shopify**: FY2024 10-K. GMV $292.3B, revenue $8.88B. 2022-2025
  GMV and revenue series from 10-K filings.

## Fee schedules (published, read December 2026)

- **DoorDash merchant pricing** (merchants.doordash.com/pricing):
  Basic 15%, Plus 25%, Premier 30% delivery commission; pickup 6% on
  all plans; commission is a percentage of order subtotal, card
  processing included.
- **DoorDash consumer fees** (help.doordash.com): variable service fee,
  15% of subtotal for most orders in the listed markets (CA, Chicago,
  NYC and others), 5% on eligible DashPass orders; delivery fee is a
  fixed per-order fee that varies by merchant (typical range $1.99 to
  $4.99; $2.99 used as the point estimate). DashPass $9.99/month.
- **Uber Eats merchant pricing**: Lite 20%, Plus 25% (30% on Uber One
  orders), Premium 30%; service fee flat 15% of subtotal; delivery fee
  $0.49 to $7.99 ($2.99 point estimate).
- **Airbnb service fees** (help center and host resources, via trade
  coverage): split model, host about 3% and guest typically under
  14.2% of subtotal; single host-only fee standardized at 15.5% of
  booking subtotal for stays booked from Dec 1 2025, 16% in Brazil and
  Mexico; guest pays no separate fee under the single-fee model.
- **Booking.com**: standard property commission about 15%; no guest
  platform fee.
- **Etsy seller fees**: $0.20 listing fee, 6.5% transaction fee on
  item plus shipping, Etsy Payments about 3% + $0.25; Offsite Ads 12%
  (sellers over $10,000 in sales, mandatory when ad-driven) or 15%
  (under $10,000, opt-out).
- **eBay selling fees**: final value fee 13.25% for most categories on
  the total amount of the sale up to $7,500, plus $0.30 per order
  ($0.40 for orders over $10); payment processing included in the
  final value fee.
- **Instacart consumer fees**: service fee about 5% of basket plus a
  delivery fee (about $3.99 typical). Retailer commission is not
  disclosed by the company.

## Notes on definitions

GMV, GOV, GBV and GTV are each company's own measure and they are not
identical: Etsy's GMS excludes shipping, DoorDash's GOV includes the
consumer's fees, Airbnb's GBV includes cleaning fees and taxes,
eBay's GMV includes shipping and taxes. The per-$100 model in
`data/fee_model.csv` exists precisely because the audited ratios are
not like-for-like.
