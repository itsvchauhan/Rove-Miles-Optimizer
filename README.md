<p align="center">
  <img src="docs/animations/route-map.svg" alt="A map checks flights from New York to nearby airports, then further out, picks the best route in gold, and a plane flies it to Los Angeles." width="100%">
</p>

Rove is a travel rewards program: its miles can be spent on flights, hotels or gift cards. **Rove Miles Optimizer is about finding cheaper ways to fly.** It is built around two ideas that normal flight searches don't show you: **synthetic routing** and **hidden city** tickets. It then works out which option gives you the most for your airline miles.

Built by a team of seven during the HUVTSP Rove internship.

## 1. Synthetic routing

Two separate tickets can cost less than one. Instead of searching only for a ticket from start to finish, you try different stops along the way, add up the two tickets and keep the cheapest pair. The second flight has to leave after the first one lands.

<img src="docs/animations/synthetic-routing.svg" alt="Example: one normal ticket costs 420 dollars. Two tickets through Stop A cost 460. Two tickets through Stop B cost 310, which saves 110 dollars." width="100%">

*Separate tickets aren't protected. If the first flight is late and you miss the second, you may have to buy a new one.*

**How the search is limited.** It tries 11 airports, looks at up to 10 offers for each flight and leaves at least 2 hours between separate tickets. Both flights are searched on the same date, so it misses overnight connections.

## 2. Hidden city

A longer flight can cost less than a shorter one. If a cheaper ticket to another city stops in the city you want, you can get off there and skip the last flight.

<img src="docs/animations/hidden-city.svg" alt="Example: a ticket to your city costs 320 dollars. A longer ticket that stops in your city costs 240, so you get off at the stop and save 80 dollars." width="100%">

*Prices in both animations are examples. Many airlines don't allow hidden city tickets, and checked bags go to the final stop.*

## The best two examples we found

Found in our July 2025 fare research. **Given the same prices, our routing code picks the same two routes.**

| | Synthetic routing | Hidden city |
| --- | --- | --- |
| **Trip** | Los Angeles to Lisbon | Denver to Istanbul |
| **Normal price** | $501 | $639 |
| **Cheaper way** | $290 (62 + 228) | $402 |
| **How** | Two separate tickets through Newark | One ticket to Munich through Istanbul, getting off in Istanbul and skipping the last flight |
| **Saved** | **$211** | **$237** |

## Then: is it worth your miles?

Rove miles can be spent directly, or moved to 22 airline and hotel programs that each set their own prices. To compare them, the app turns every price back into Rove miles:

1. **Convert.** Multiply the program's price by its transfer ratio. 21 programs are 1 to 1, and Accor takes 1.5 Rove miles for each point.
2. **Take off taxes.** You still pay these in cash, so they make the miles worth less.
3. **Score.** (cash price − taxes) ÷ Rove miles = what each mile is worth.
4. **Rank.** Drop anything you can't afford, then put the best value first.

For example, take a $512 Delta business class ticket, with made-up award prices:

| Pay with | Rove miles | Taxes | Each mile is worth |
| --- | --- | --- | --- |
| Virgin Atlantic Flying Club | 22,500 | $6 | **2.25¢** |
| Air France-KLM Flying Blue | 27,500 | $6 | 1.84¢ |
| Booking directly with Rove | 36,572 | $0 | 1.40¢ |

Run `python main/conversion.py` to see every ratio and the full example. Ratios are from [Rove's website](https://www.rove.com/), checked in January 2027. Short-term transfer bonuses can be added in [`main/conversion.py`](main/conversion.py).

The more a ticket would have cost in cash, the more each mile gets you.

<img src="docs/animations/value.svg" alt="For the same 12,500 miles, a 189 dollar ticket is worth 1.51 cents a mile, a 249 dollar ticket 1.99 cents and a 312 dollar ticket 2.50 cents." width="100%">

## The app

**Home.** Set your miles balance and filters on the left, then pick a tab.

<img src="docs/screenshots/home.png" alt="The home screen with quick settings and an overview of how the app works" width="100%">

**Search.** Enter a route, a hotel city and dates. Flights and hotels come back ranked by what each mile is worth, in cents per mile (CPM). Open a flight to compare every way to pay for it.

<img src="docs/screenshots/search.png" alt="Search results for JFK to LAX: a best overall value, three flights and two hotels ranked by cents per mile, and a table comparing seven ways to pay for the first flight" width="100%">

**Analysis.** Compare the options in a chart and see the route on a map.

<img src="docs/screenshots/analysis.png" alt="The analysis page with a comparison chart and a route map from New York to Los Angeles" width="100%">

**Calculator.** Check how much you save by paying with miles instead of cash.

<img src="docs/screenshots/calculator.png" alt="The savings calculator showing 250 dollars saved on a 500 dollar fare" width="100%">

<sub>Screenshots are from a local run with the app's built-in sample prices.</sub>

## The flight data collector

[`data_collector.py`](data_collector.py) gathered flight offers from Amadeus into a CSV file and a SQLite database. It searches four routes (Madrid to Barcelona, New York to Los Angeles, Berlin to Paris and London to San Francisco) for every day from August 1 to September 1, 2025, pausing between requests to stay within the limits. It records prices, airlines, times and dates, then prints totals by route and airline.

**One run made 128 searches and stored 5,634 flight offers from 37 airlines.**

<img src="docs/screenshots/flight-database.png" alt="Part of the stored flight data: London to San Francisco offers for August 1, 2025, with airports, times, airline, flight number, aircraft and price" width="100%">

This was a one-time snapshot from July 24, 2025. It ran against Amadeus's test system, so the prices it returned were not real fares.

## What works today

| Part | Status |
| --- | --- |
| Converting Rove miles to 22 airline and hotel programs | Working, with Rove's real ratios |
| Ranking flights and hotels by value per mile, after taxes | Working, with sample prices |
| Ranking gift cards | Off for now. We only have the miles you earn for buying one, not what one costs in miles |
| Charts, route map and savings calculator | Working |
| Synthetic routing | Working on sample fares, not connected to the app yet |
| Hidden city | Working on sample fares, not connected to the app yet |

The two routing ideas needed more flight data than the free Amadeus plan offered. Amadeus then closed that service in July 2026, so live flight and hotel lookups no longer work either. Both routing searches accept any flight data client that behaves like Amadeus's, so another provider could be plugged in.

## What I worked on

- **Synthetic routing and hidden city:** helped write the search and optimization algorithms behind both. They combine separate flights, check every stop along the way and rank the cheapest trips ([`main/routing.py`](main/routing.py)). The [best two examples we found](#the-best-two-examples-we-found) saved $211 and $237. They are separate from the made-up sample fares in the demo below
- **Database:** helped design the SQL database, and wrote the code that saves flight data to it and reads it back
- **Booking dashboard:** worked on the dashboard for comparing flights, hotels and gift cards by what each mile is worth, for a rewards program covering 140+ airlines, 200,000+ hotels and 7,000+ merchants
- **Miles calculator:** worked on the gift card and value-per-mile calculator ([`CPM.py`](CPM.py))
- **Pitch:** presented the project to Rove's President

## Built with

Python, Streamlit, pandas and SQLite, with flight data from Amadeus.

<details>
<summary><b>Run it yourself</b></summary>
<br>

Try the two routing ideas on made-up sample fares, then on the prices from our two best examples. This needs nothing but Python:

```bash
python main/routing.py
```

```text
Sample fares, not live prices

SYNTHETIC ROUTING: JFK to LAX, one normal ticket is $420.00
  Two tickets through YYZ (DL & AC): $310.00, saves $110.00
  Two tickets through ORD (UA & AA): $460.00, no saving

HIDDEN CITY: BOS to ORD, one normal ticket is $320.00
  Ticket to YYZ, get off at ORD (UA): $240.00, saves $80.00

Prices from our July 2025 research, with made-up airlines and times

SYNTHETIC ROUTING: LAX to LIS, one normal ticket is $501.00
  Two tickets through EWR (UA & TP): $290.00, saves $211.00

HIDDEN CITY: DEN to IST, one normal ticket is $639.00
  Ticket to MUC, get off at IST (TK): $402.00, saves $237.00
```

Run the full app:

```bash
cd main
pip install -r requirements.txt
streamlit run app.py
```

The app waits 20 to 25 seconds on each flight and hotel search on purpose, to imitate a live service while it runs on sample data.

| File | What it does |
| --- | --- |
| [`main/app.py`](main/app.py) | The app itself |
| [`main/algorithm.py`](main/algorithm.py) | Works out and ranks the value of each option |
| [`main/conversion.py`](main/conversion.py) | Converts points to Rove miles and compares every way to pay |
| [`tests/test_conversion.py`](tests/test_conversion.py) | Checks the conversion and ranking |
| [`main/routing.py`](main/routing.py) | Synthetic routing and hidden city |
| [`data_collector.py`](data_collector.py) | Collected flight offers into CSV and SQLite |

</details>

## Team

[Sumedh K.](https://github.com/TerminalX3), [ABasa08](https://github.com/ABasa08), [Vansh Chauhan](https://github.com/itsvchauhan) and four other teammates
