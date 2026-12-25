# Park+ app teardown (Android)

Walked on 26 Dec 2026, about 03:10 to 03:20 IST, on Aditya's Android phone, already logged in. Park+ app
version 6.2.80 (`com.ovunque.parkwheels`) plus the companion app Park+ Drive Assist
(`com.parkplus.driveassist`). Location permission was **not** granted, so the app placed the user with a
coarse fallback position in Gurugram. Browse only: nothing was paid, booked, submitted or added to cart,
and no vehicle number, PAN or income was typed.

Seconds are estimates for a first-time user reading each screen. Taps count from the screen before.

## Features and funnels found

**Bottom tabs:** Home, Insurance, Instant Cash, Community. The last three open as full pages with a back arrow
and hide the tab bar, so they don't behave like tabs (`29_instant_cash_tab.png`, `31_community_tab.png`).

**Home grid ("Your Car Needs"):** FASTag, Insurance (sometimes labelled "90% discount"), Challan, Car Spa, Store,
Car Loan, Get Loan, More. Parking is **not** on home (`02_home.png`).

**More → All Services:** For your car (Valet, Challan, Sell Car, Car Owner Reviews, Message Vehicle Owner, Test
Drive, Car Servicing, Explore Car Dealers, Search Vehicle, Insurance, Check Friend's Car, Hire a valet, Hire a
Driver, Buy Petrol, Park+ Tag Activation), Loans (Credit Score, Personal Loan, Car Loan), Shopping (Store),
Earn free Park+ petrol (Daily Quiz, Spin & Win), Buy discounted petrol, **Trips and travel (FASTag Recharge,
Parking, Car Servicing, Hire a Driver)**, Park+ social (Car Owner Reviews, Community, Offence Reporter, Chat With
Car Owners) (`03`, `04`, `05_more_menu*.png`).

**Profile menu:** My Vehicles, My Money, Park+ Wallet, My Credit Score, My Orders, My Rewards, Car Insurance,
Park+ for Enterprises, Park+ Finance, Alerts & Notifications, Saved Addresses, Scan QR, Manage Payment Methods,
Account Preferences, Help & Support (`33`, `34_account_menu*.png`).

**Other entry points:** home search with "Ask Anything" AI prompts (`37`, `38`), floating "Ask" button on home,
launch pop-up offer (`01_home.png`), rotating "Add your car" offer card.

**Companion app, Drive Assist:** onboarding for speed-camera / challan-zone alerts and fuel/EV stops, then a
location + notification permission wall (`44` to `47`).

**Funnels walked:** 1 Parking (the idea), 2 Valet, 3 FASTag, 4 Challan, 5 Insurance, 6 Loans / Instant Cash
(the KYC step), 7 Store, 8 Offers and rewards, 9 Search, 10 Community, 11 Account, 12 Help and support,
13 Drive Assist onboarding. There was no sign-up funnel because the account was already logged in. The only
KYC step seen was the loan's PAN-and-income form.

## Step table

| Funnel | Step | Screen file | Taps | Seconds (est.) | What slowed or confused a customer here |
|---|---|---|---|---|---|
| Home | App launch | 01_home.png | 0 | 4 | A full-screen "25% OFF challan" pop-up covers home. The card behind it says "50% OFF on Challan payments", so two different discounts appear on one screen. |
| Home | Home without pop-up | 02_home.png | 1 | 5 | No parking tile. The "Add your car" offer rotates between 50% challan, 90% insurance and ₹100 FASTag, and a "See your friends' cars" banner asks for contacts. |
| Parking | Find the feature | 03_more_menu.png | 1 | 6 | Parking is not in "For your car", the first section of All Services. Only Valet and Hire a valet are. |
| Parking | Scroll | 04_more_menu_scrolled.png | 1 swipe | 4 | Loans, Store, Daily Quiz, Spin & Win and petrol all come before parking. |
| Parking | Parking tile found | 05_more_menu_trips.png | 1 swipe | 4 | Parking sits under "Trips and travel", two scrolls down: 1 tap and 2 swipes from home, about 15 s of hunting. |
| Parking | Open parking | 06_parking_landing.png | 1 | 3 | The OS location prompt opens straight away, before the user sees any value. |
| Parking | After "Don't allow" | 07_parking_no_location.png | 1 | 5 | A "Confirm pickup date & time" sheet for a valet site the app picked opened over the map. The user never chose that site. |
| Parking | Close (X) the sheet | 08_parking_home.png | 1 | 4 | The X **moved forward** to a valet "Payment Summary" with 8 AM pre-filled, then asked to "Add new vehicle". Reproduced a second time (`13`, `14`). |
| Parking | Map | 09_parking_payment_summary.png | 1 | 6 | (File name is wrong: this is the map.) The card shows price, distance and "Valet available". It has **no free-spot count, no "last updated" time and no confidence**. |
| Parking | List view | 10_parking_list.png | 1 | 8 | "4 parking sites near you": price and distance only. The list is not sorted by distance (1.47 km above 524 m), and "₹0" could mean free or unknown. |
| Parking | Site detail (non-bookable) | 11_parking_site_detail.png | 1 | 8 | "**Booking is not available at this site. You can park here as per availability.**" The user can't tell if a spot is free before driving. 1 rating, "Booked 1 times". The same lot shows 524 m in the list and 988 m here. |
| Parking | Bottom of detail | 12_parking_site_detail_bottom.png | 1 swipe | 5 | The only fallback is "Couldn't book a parking spot here? … Go ahead", a request to make the site bookable. It gives no help for today's trip. |
| Parking | Valet card → date sheet | 13_parking_valet_detail.png | 1 | 6 | A valet card skips any detail page. The sheet says "pickup" while the next screen says "Arrival", and slots run only 8 AM to 7 PM. |
| Parking | X on date sheet | 14_parking_valet_close_test.png | 1 | 3 | Confirmed: X behaves like "Proceed". |
| Parking | Search box | 15_parking_search_suggest.png | 1 | 3 | "Top searches" is a fixed list of Gurugram lots. |
| Parking | Type "cyber hub" | 16_parking_search_results.png | 1 + typing | 8 | Suggestions are generic place names. None says whether Park+ has parking there. |
| Parking | Destination map | 17_parking_search_cyberhub.png | 1 | 6 | Pins show distance only, with no price or availability, so the user has to tap each one. |
| Parking | Destination list | 18_parking_search_list.png | 1 | 10 | "10 parking sites near you" (it means near the destination). Prices come in mixed units (₹30/2hr, ₹100/4hr, ₹20/hr, ₹50/2hr) that can't be compared at a glance. Photos are screenshots with black bars. One card shows "Pay cash" with "Book now". |
| Parking | Detail of the "Book now" lot | 19_parking_bookable_detail.png | 1 | 8 | The list said "Book now", but the detail page says "Booking is not available at this site". |
| Parking | Tap "Book now" | 20_parking_book_now.png | 1 | 5 | **Dead end.** "Book now" opens the same "Booking is not available" page. |
| Parking | My booking | 21_parking_my_booking.png | 1 | 3 | Empty state with no title and no next step: "No orders found". |
| Parking | Another lot's detail | 22_parking_directions_handoff.png | 1 | 6 | (File name is wrong: it's a lot detail.) The lot photo is a **Windows desktop screenshot stamped 07-12-2021**, about five years old. Nothing tells the user how fresh the listing is. |
| Valet | Valet tile | 43_valet_landing.png | 2 | 4 | Opens the exact same map as "Parking". Valet, Hire a valet and Parking are three tiles for one screen. |
| FASTag | Landing | 23_fastag_landing.png | 1 | 6 | Clear: one input and "Recharge now". Social proof ("1859 recharges in the last hour"). |
| FASTag | Buy FASTag | 24_fastag_buy.png | 1 | 4 | Asks for the vehicle number before showing any price or delivery time. |
| FASTag | Support headset | 25_help_fastag_support.png | 1 | 6 | Opening support **auto-sent** "Hi, I have an issue related to FASTag". The bot "Ferrari" offers a fixed menu, agents are offline, and there's no reference number or phone. |
| Challan | Landing | 26_challan_landing.png | 1 | 8 | Vehicle number gate. A "legal fee" (₹85 online, ₹761 court) is charged on top of the fine and is easy to miss among the discount banners. |
| Challan | Scrolled | 27_challan_scrolled.png | 1 swipe | 6 | Testimonials and a referral prompt, but **no settlement time anywhere**, which is the main complaint in reviews (RESEARCH.md). |
| Insurance | Insurance tab | 28_insurance_tab.png | 1 | 6 | "Renew in 90 seconds" lists Select plan → **Complete payment → Upload documents**: the user pays before learning whether their documents pass. The "90% off" from home is not shown here. |
| Loans | Instant Cash tab | 29_instant_cash_tab.png | 1 | 5 | A whole bottom tab goes to a loan marketplace, the cross-sell reviews complain about. |
| Loans | Check now (KYC) | 30_instant_cash_kyc.png | 1 | 5 | PAN and monthly income on the first tap. Rates conflict across the app: 9.99% here, 8.25% on the home banner, 7.8% in Rewards (`42`). |
| Home | Nudge | 32_home_emi_nudge.png | 0 | 3 | "Car EMI missed? Credit score may get impacted", shown to an account with no car added. |
| Community | Community tab | 31_community_tab.png | 2 | 5 | A social feed whose first post pushes a WhatsApp channel. No parking tips or crowd reports. |
| Account | Profile | 33_account_menu.png | 1 | 5 | Logged in, but greeted as "Hi, Stranger". Promo badges inside the account menu. |
| Account | Profile bottom | 34_account_menu_bottom.png | 1 swipe | 4 | Help & Support is the last row, under the promos. |
| Help | Help & support | 35_help_support.png | 1 | 6 | "Agents offline" is shown in **green**. "We'll respond by 9 AM" contradicts "Hours: 8 AM to 9 PM". |
| Help | Help topics | 36_help_support_bottom.png | 1 swipe | 5 | 19 topic tiles. No phone number, email or ticket status. Picking a topic starts a bot chat. |
| Search | Home search | 37_search_parking.png | 1 | 3 | "Parking" is not in Trending searches. |
| Search | Type "parking" | 38_search_parking_results.png | typing | 4 | Works: Parking is the first result. Store products then push the other services down. |
| Store | Store entry | 39_store_landing.png | 1 | 3 | Another full-screen pop-up ("Mystery rewards"). |
| Store | Store home | 40_store_home.png | 1 | 4 | Clear categories. |
| Store | Product | 41_store_product.png | 1 | 6 | I tapped a car charger and got a car inflator (the carousel had moved). Prices mix ₹ with "ml of petrol". Stopped before Add to cart. |
| Offers | My Rewards | 42_rewards.png | 2 | 4 | Empty state "You don't have any reward" doesn't say how to earn one. Loan ad at the top. |
| Drive Assist | Onboarding 1 to 3 | 44_driveassist_open.png, 45_driveassist_onboard2.png, 46_driveassist_onboard3.png | 2 | 12 | Clear story: cameras, challan zones, fuel and EV stops. It never mentions **parking at the destination**, the last step of the same drive. |
| Drive Assist | Permission wall | 47_driveassist_onboard4.png | 1 | 4 | "Allow and continue" is the only way forward. There's no "Not now", and Back just returns to onboarding. Stopped here. |

## Where customers drop

- **Parking:** "Book now" opens "Booking is not available at this site. You can park here as per availability" (`20`, `11`). The customer still doesn't know whether a spot is free, so they leave to drive and hope.
- **Valet:** the date sheet's X moves forward to payment instead of closing (`13`, `14`, `08`). Users who only wanted to look back out.
- **FASTag:** buying asks for the vehicle number before any price (`24`).
- **Challan:** no settlement time after the vehicle-number gate (`26`, `27`). The legal fee shows up without any promise of when the challan will be cleared.
- **Insurance:** pay first, upload documents after (`28`).
- **Loans:** PAN and income on the first tap (`30`).
- **Store:** a pop-up on entry, then the wrong product from the carousel (`39`, `41`).
- **Offers and rewards:** the empty state doesn't say how to earn (`42`), and the offers people see contradict each other (`01`, `02`).
- **Search:** fine. Parking is found when typed (`38`).
- **Community:** no reason to stay for a car-task user. The top post sends them off to WhatsApp (`31`).
- **Account:** nothing breaks. It's mostly promos (`33`, `34`).
- **Help and support:** a bot menu, agents offline, no phone or ticket number (`25`, `35`, `36`).
- **Drive Assist:** the permission wall with no skip (`47`).

## Friction points

1. **"Is a spot free?" is never answered.** Every parking card and detail page shows price, distance and
   photos. None shows free spots, a last-updated time or a confidence level, and most lots say "Booking is
   not available … park here as per availability" (`09_parking_payment_summary.png`, `10_parking_list.png`,
   `11_parking_site_detail.png`, `19_parking_bookable_detail.png`). The customer finds out only after driving
   there, which is the "availability not always accurate" complaint in RESEARCH.md.
2. **"Book now" leads to "Booking is not available."** The list promises a booking and the detail page takes
   it back (`18_parking_search_list.png` → `20_parking_book_now.png`). The one action that looks reliable
   isn't, and that costs trust in every other card.
3. **Stale, inconsistent listing data.** One lot photo is a desktop screenshot dated 07-12-2021
   (`22_parking_directions_handoff.png`). The same lot is 524 m in the list and 988 m on another lot's page
   (`10`, `11`). Prices come in four different units (`18`). The customer has no way to judge how current
   any of it is.
4. **Parking is hard to reach and leaks into valet booking.** Parking isn't on home. It's 1 tap and 2 swipes
   down All Services (`02` to `05`). Opening it popped a valet pickup sheet the user never chose, whose X
   moves forward to Payment Summary (`07`, `08`, `13`, `14`). The idea's own name, Park+, isn't the easy path
   in the app.
5. **No human when it goes wrong.** Support auto-sends a message, routes to a bot menu, shows "agents offline"
   in green and gives no phone number or reference (`25_help_fastag_support.png`, `35_help_support.png`,
   `36_help_support_bottom.png`). This matches the reviews quoted in RESEARCH.md about not reaching a human.

## What the app does well

- Typed search works: "parking" returns the Parking feature first, and "cyber hub" returns 10 lots with
  map and list views (`38`, `17`, `18`).
- FASTag recharge is one input and one button, with clear social proof, and the bank list is visible up front (`23`).
- Lot detail pages already carry ratings, booking counts and photos (`19`). A freshness or confidence field
  would fit into that layout without a redesign.

## Notes on method and privacy

- I didn't grant location, so distances on the first parking screens (`09` to `12`, `43`) are measured from a
  fallback position near Aditya. Those screens and the valet sheets that name a site near him (`07`, `08`,
  `13`, `14`) stay in research/screens/ only.
- `33_account_menu.png` shows Aditya's phone number and stays private. `26`, `27` and `29` show the names and
  photos of real people (lawyers and testimonials) and aren't copied for the deck.
- Opening FASTag support sent one automatic message ("Hi, I have an issue related to FASTag"). The app sent it
  when the chat opened. I tapped nothing inside the chat.
- Image cropping tools weren't available in this run, so report/screens/ holds whole screens, picked only from
  screens that show no personal details (checked one by one): `home_launch_popup`, `parking_buried_in_menu`,
  `parking_search_generic_places`, `parking_map_pins_distance_only`, `parking_list_mixed_units`,
  `parking_book_now_dead_end`, `parking_stale_2021_photo`, `help_bot_menu`, `help_agents_offline`,
  `insurance_pay_before_docs`, `home_emi_nudge`, `driveassist_permission_wall`. The status bar in each shows
  only time, battery and generic notification icons.
- Not walked: FASTag recharge, challan lookup and the valet booking past the vehicle step, because each needs
  a vehicle number or a payment.

Personal details removed: yes
