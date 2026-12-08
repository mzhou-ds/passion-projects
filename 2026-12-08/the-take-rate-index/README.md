# The Take Rate Index: What Marketplaces Really Keep From Every $100

**Build #90 — tech-industry — 2026-12-08**

I worked at Lyft and DoorDash. I have spent years inside two-sided
marketplaces, and I still did not know what they actually charge. Not the
headline rate. The real toll, counted from both sides of the transaction,
on the same $100 of value. This build measures it.

Every marketplace publishes a take rate, revenue divided by gross
transaction volume. DoorDash says 13 percent. Airbnb says 14 percent.
Those numbers are true and they are also, in the practical sense, wrong.
They divide by different denominators, they count different things, and
they leave out the fees charged to the other side of the trade. Nobody
has put the toll of every major marketplace on one like-for-like basis:
audited 10-K revenue and volume, plus the published fee schedule,
restated as dollars kept per $100 of the underlying good or service.

## Why this would surprise someone who knows the field

People who know marketplaces know the headline commissions. DoorDash
charges restaurants 15 to 30 percent. Uber keeps about 30 percent of a
fare. Airbnb charges about 14 percent. What nobody has measured is the
total extraction, both sides added together, on the same dollar. Do that
and the ranking inverts. DoorDash, the platform that reports the lowest
take rate of any food or ride marketplace at 13.4 percent, extracts the
most per dollar of underlying value: about $50 of every $30 food order,
once the restaurant commission and the diner's service and delivery fees
are added up. Airbnb, the platform with the reputation for nickel-and-
diming guests, is one of the cheapest at about $17 per $100 night. And
Lyft, the underdog in the rideshare story, keeps a bigger cut of every
fare than Uber: 36 percent against 30. The surprise is not that the toll
exists. It is that the toll you hear about and the toll you pay are
different numbers, and the gap runs in the direction the platforms
prefer.

## The headline findings

**1. The cheapest-looking marketplace is the most expensive.**
DoorDash reports a 13.4 percent take rate on $80.2 billion of marketplace
order value. But that denominator already contains the consumer fees, so
the toll is hiding inside its own base. On a $30 food order on the
standard Plus plan, the restaurant pays $7.50 in commission, the diner
pays $4.50 in service fees and $2.99 in delivery fees. The platform
keeps $14.99, which is 50 percent of the food's value. Uber Eats is the
same: 25 percent commission plus a 15 percent service fee plus delivery
works out to about $15 on a $30 order. The food delivery toll is not
13 percent. It is half the meal.

**2. Lyft takes more than Uber, and the driver knows it.**
Lyft kept $5.79 billion of $16.10 billion in gross bookings in 2024, a
35.9 percent take rate. Uber Mobility kept $25.09 billion of $83.02
billion, 30.2 percent. The gap is 5.7 points, worth about $920 million
a year at Lyft's volume if Lyft matched Uber's rate. Lyft's own history
makes the point sharper: its take rate was 26.8 percent in 2018, when
its S-1 bragged about revenue as a share of bookings. A driver kept 73
cents of every fare dollar then. In 2024 the driver kept 64 cents.
Lyft eased to 34.1 percent in 2025 after its 70 percent driver-pay
commitment, which tells you the pressure that produced the easing.

**3. Etsy's growth is now entirely toll, not volume.**
Etsy's take rate climbed from 17.3 percent in 2021 to 24.2 percent in
2025, up 690 basis points in four years. Over the same stretch its
gross merchandise sales fell from $13.5 billion to $11.9 billion.
Revenue still grew 24 percent, and a log decomposition shows more than
100 percent of that growth came from raising the toll, because volume
shrank. The mechanism is visible in the fee schedule: the base sale
costs a seller about $10 per $100, but a sale that comes through
Offsite Ads costs about $22, and for sellers over $10,000 in annual
sales the ads are mandatory. eBay is the same shape at a lower level:
74 percent of its 2019-2025 revenue growth came from the toll, 24
percent from volume. The contrast cases are Airbnb and Shopify, where
93 and 90 percent of revenue growth came from more volume, not a
bigger cut.

**4. The toll is creeping everywhere the winner has already won.**
Lyft 26.8 to 35.9 percent. Etsy 17.3 to 24.2. eBay 10.3 to 13.9.
Uber Mobility's revenue margin rose from 28.7 to 30.3 percent in a
single year, Q4 2023 to Q4 2024. Airbnb is the exception that proves
the rule: its take rate has sat at 13 to 14 percent since 2020, and
it just cut the total toll on a stay from 17.2 to 15.5 percent by
folding the guest fee into a single host fee. When a marketplace
still has to win, the toll stays flat. When it has already won, the
toll rises a point or two a year, quietly, forever.

## The reported take rate, FY2024

Revenue divided by gross transaction volume, from company filings.
This is the number the platforms report or that falls out of their
own arithmetic. The definitions differ, which is part of the story.

| Platform | Gross volume | Revenue | Take rate |
|---|---:|---:|---:|
| Lyft | $16.1B | $5.79B | 35.9% |
| Uber Mobility | $83.0B | $25.09B | 30.2% |
| Uber (blended) | $162.8B | $43.98B | 27.0% |
| Etsy | $12.6B | $2.81B | 22.3% |
| Booking Holdings | $165.6B | $23.74B | 14.3% |
| eBay | $74.7B | $10.28B | 13.8% |
| Airbnb | $81.8B | $11.10B | 13.6% |
| DoorDash | $80.2B | $10.72B | 13.4% |
| Instacart | $33.5B | $3.38B | 10.1% |
| Shopify (control) | $292.3B | $8.88B | 3.0% |

![Reported take rate, FY2024](charts/01_take_rate_2024.png)

## The toll you actually pay per $100

Same $100 of underlying value, both sides added, from the published
fee schedules. Food delivery is modelled on a $30 food subtotal, near
the $31 average order, with the Plus plan and no membership.

| Platform | Supplier pays | Consumer pays | Total per $100 |
|---|---:|---:|---:|
| DoorDash (Plus, non-member) | $25.00 | $25.00 | **$50.00** |
| Uber Eats (Plus, non-member) | $25.00 | $25.00 | **$50.00** |
| Lyft | $35.90 | $0 | $35.90 |
| Uber Mobility | $30.20 | $0 | $30.20 |
| Etsy (ad-driven sale) | $21.95 | $0 | $21.95 |
| Airbnb (split fee) | $3.00 | $14.20 | $17.20 |
| Airbnb (single fee, 2025) | $15.50 | $0 | $15.50 |
| Booking.com | $15.00 | $0 | $15.00 |
| eBay | $13.65 | $0 | $13.65 |
| Etsy (base sale) | $9.95 | $0 | $9.95 |
| Instacart* | n/d | $8.99 | $8.99+ |

\* Instacart's retailer commission is not disclosed, so $8.99 is a lower
bound: the 5 percent service fee plus about $3.99 delivery on a $100
basket, consumer side only.

![Total extraction per $100](charts/02_per_100_extraction.png)

Three things jump out. First, food delivery is in a league of its own:
the only category where the toll approaches half the value of the thing
being sold. Second, rides are the most expensive single-side toll in
the index, and the driver bears all of it. Third, the goods marketplaces
split cleanly: eBay charges a flat 13.25 percent final value fee and
that is that, while Etsy's toll doubles from $10 to $22 the moment a
sale comes through its own ads.

## One $30 DoorDash order, dollar by dollar

The average DoorDash order carried $31.06 of gross order value in 2024.
On a $30 food subtotal, Plus plan, no DashPass:

- Food subtotal: $30.00. The restaurant keeps $22.50 after its 25
  percent commission.
- Service fee, 15 percent: $4.50, paid by the diner.
- Delivery fee: $2.99, paid by the diner.
- The diner pays $37.49 before tax and tip. DoorDash keeps $14.99.

The same order on Basic (15 percent) costs the ecosystem $11.99, or
40 percent. On Premier (30 percent) it costs $16.49, or 55 percent.
With DashPass, the delivery fee drops to zero and the service fee to
5 percent, so the toll falls to $9.00, or 30 percent. Membership is
not a perk. It is a 20-point discount on the toll, which is why
DoorDash pushes it so hard.

![One $30 DoorDash order](charts/05_doordash_order.png)

Note what is left out: menu markup. Many restaurants list higher prices
inside the app than in the dining room, often 10 to 20 percent. Add
that and the diner's true premium over the in-store price is higher
still. The $14.99 is the platform's cut, not the consumer's total cost.

## The denominator trick

DoorDash's 13.4 percent is not a lie, but it is a choice of denominator.
Gross order value counts everything the consumer pays, including the
service and delivery fees, so the toll is partly inside the base it is
divided by. Restate it and the picture changes:

- Revenue / gross order value: 13.4 percent (the reported number).
- Revenue / merchant sales (about $60 billion, per DoorDash's own
  shareholder letter): 17.9 percent.
- Revenue / food subtotal on a typical order: about 50 percent, once
  the consumer's fees are counted as part of the toll rather than part
  of the base.

The same trick runs the other way at Etsy. Its GMS excludes shipping,
so revenue divided by GMS slightly overstates the toll on the item
itself. None of this is fraud. It is the ordinary consequence of
letting each company define its own denominator, and it is why a
like-for-like model has to be built from the fee schedules, not from
the earnings releases alone.

## The creep

![Take-rate creep](charts/03_take_rate_creep.png)

Lyft's take rate rose 9 points in six years. Etsy's rose 7 points in
four. eBay's rose 3.6 points in six. Uber Mobility's quarterly margin
rose 1.6 points in one year. Airbnb and Shopify are flat, and they are
the two platforms still growing mostly by adding volume. The pattern
is the classic marketplace lifecycle: subsidize both sides to win,
then raise the toll a point a year once switching costs and liquidity
make it stick. The toll is the moat, monetized.

## Where the revenue growth came from

Revenue equals volume times take rate, so growth decomposes exactly
into the two. Using log shares (they sum to 100 percent subject to
rounding in the published figures):

![Growth decomposition](charts/04_growth_decomposition.png)

| Platform | Period | Revenue growth | From volume | From toll |
|---|---|---:|---:|---:|
| Etsy | 2021-2025 | +24% | -58% | +157% |
| eBay | 2019-2025 | +50% | +24% | +74% |
| Lyft | 2018-2024 | +168% | +70% | +30% |
| DoorDash | 2022-2024 | +63% | +83% | +18% |
| Shopify | 2022-2025 | +106% | +90% | +10% |
| Airbnb | 2021-2025 | +104% | +93% | +6% |

Read the Etsy row carefully. Its revenue grew while its marketplace
shrank. Every dollar of growth, and then some, came from charging
sellers more for the same shrinking pie. That is a toll at its ceiling:
in 2025 Etsy's marketplace revenue fell year over year for the first
time even as the take rate hit 24.2 percent. There is a natural limit
to this game, and Etsy is the first platform in the index to have
found it.

## Who pays

The split matters as much as the size. Rides put the whole toll on the
driver. Goods put it on the seller. Booking.com puts it on the property
and charges the guest nothing, which is why it feels cheap to book even
though the hotel pays 15 percent. Airbnb split it, 3 percent host and
about 14 percent guest, and then in late 2025 moved the whole thing
onto the host at 15.5 percent. The total fell slightly, from 17.2 to
15.5 percent, but the host's visible cut jumped fivefold, from 3 to
15.5 percent. A host who wants the same net payout has to raise the
nightly rate about 15 percent. Expect to see that in nightly rates
through 2026. Food delivery is the only category that taxes both
sides heavily, which is also why it is the only category where the
total reaches 50 percent: neither side sees the full number, so
neither side revolts.

## What an operator would do with this

- **If you run a restaurant:** pickup is 6 percent on every DoorDash
  plan against 15 to 30 percent for delivery, and your own online
  ordering is commission-free. Every order you move from delivery to
  pickup or direct saves 9 to 24 points. DashPass members are the
  cheapest delivery customers to serve, because the membership absorbs
  the consumer side of the toll.
- **If you drive:** Lyft pays 64 cents on the dollar, Uber about 70.
  The gap narrowed in 2025 after Lyft's pay commitment, so multi-app
  and watch the quarterly margin, not the headline.
- **If you sell on Etsy:** the base toll is $10 per $100, the ad-driven
  toll is $22. If your sales come through Offsite Ads and you are over
  the $10,000 threshold, the ads are mandatory, which means your real
  take rate is the high one. Price for it or drive your own traffic.
- **If you host on Airbnb:** the single fee is a small total cut, but
  it lands entirely on you. Raise rates about 15 percent to hold your
  net, or accept the lower payout for the cleaner guest price.
- **If you are building a marketplace:** the index is a map of where
  the toll can go. Shopify at 3 percent is the control case: sell the
  tools, not the demand, and the take rate stays low forever. The
  demand aggregators all ended up at 10 to 36 percent, and every one
  of them raised it after winning. Price your take rate for the end
  state, not the launch.

## Method and caveats

Audited figures are FY2024 company-reported gross transaction volume
and revenue, recomputed in `src/analyze.py` from the CSVs in `data/`.
The per-$100 model applies each platform's published fee schedule as
of late 2026 to a standardized transaction: a $100 fare, a $100 night,
a $100 item, a $30 food subtotal, a $100 grocery basket. Taxes and
tips are excluded throughout. Delivery fees use point estimates inside
published ranges ($2.99 for DoorDash and Uber Eats) and the README
states the range. Uber's blended 27.0 percent includes Freight, which
is booked gross and carries a thin spread; the Mobility segment rate
of 30.2 percent is the cleaner rideshare number. Lyft's 2025 figures
are company-reported ($18.5 billion gross bookings, $6.32 billion
revenue). Instacart's retailer commission is not disclosed, so its
per-$100 figure is a consumer-side lower bound. GMV definitions differ
across companies (Etsy's GMS excludes shipping; DoorDash's GOV includes
consumer fees; Airbnb's GBV includes cleaning fees and taxes), which is
exactly why the fee-schedule model exists alongside the audited table.

## Reproduce it

```bash
python3 src/analyze.py   # recomputes every derived number, rebuilds all charts
```

Inputs live in `data/` as CSVs with sources in `SOURCES.md`. The
interactive version of the per-$100 model is `explorer.html`: pick a
platform, set the order size, plan and membership, and it shows who
pays what.

## Sources

See [SOURCES.md](SOURCES.md). Primary sources are company earnings
releases and SEC filings (Uber, Lyft, DoorDash, Airbnb, Booking
Holdings, Etsy, eBay, Instacart, Shopify), company fee-schedule pages
(DoorDash merchant pricing, DoorDash consumer fees, Airbnb service
fees, eBay selling fees, Etsy seller fees), and Lyft's S-1 for the
2016-2018 take-rate series.
