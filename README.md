<p align="center">
  <img src="docs/flight-map.svg" alt="A map checks flights from New York to nearby airports, then further out, picks the best route in gold, and a plane flies it to Los Angeles." width="100%">
</p>

**Rove Miles Optimizer tells you the best way to spend your airline miles.** Enter how many miles you have and where you want to go. It compares flights, hotels and gift cards, then ranks them by what each mile is worth.

Built by a team of three during the HUVTSP Rove internship, July to August 2025. This is my fork of the [original repo](https://github.com/TerminalX3/Rove_x3t-Internship).

## The idea

A mile has no fixed price. The same 12,500 miles can buy a cheap ticket or an expensive one, so the more the ticket would have cost in cash, the more each mile is worth.

<img src="docs/value.svg" alt="For the same 12,500 miles, a 189 dollar ticket is worth 1.51 cents a mile, a 249 dollar ticket 1.99 cents and a 312 dollar ticket 2.50 cents." width="100%">

*These are sample fares from the app.*

## What it does

- Ranks flights, hotels and gift cards by value per mile
- Shows the top three in each group and the best one overall
- Presents results with charts, a route map and a savings calculator

## Finding cheaper routes

I also explored two ways to get to the same place for less. These are early experiments and aren't switched on in the app, because the free flight data didn't support them. Many airlines don't allow hidden-city tickets.

<img src="docs/routes.svg" alt="Split ticket: buy two shorter flights separately. Hidden city: book a longer flight and get off at the stopover." width="100%">

## What I worked on

- The gift card and value-per-mile calculator ([`CPM.py`](CPM.py))
- The two cheaper-route experiments ([`main/unused.py`](main/unused.py))

## Built with

Python, Streamlit, pandas and SQLite, with flight data from Amadeus.

> [!NOTE]
> The app uses sample prices, so results are for demonstration. The Amadeus service it was built on shut down in July 2026, so live lookups and hotel search no longer work.

<details>
<summary><b>Run it yourself</b></summary>
<br>

```bash
cd main
pip install -r requirements.txt
streamlit run app.py
```

Each search has a built-in delay of about 20 seconds.

| File | What it does |
| --- | --- |
| [`main/app.py`](main/app.py) | The app itself |
| [`main/algorithm.py`](main/algorithm.py) | Works out and ranks the value of each option |
| [`main.py`](main.py) | Collected flight offers into CSV and SQLite ([guide](docs/DATA_COLLECTOR.md)) |

</details>

## Team

[Sumedh K.](https://github.com/TerminalX3), [ABasa08](https://github.com/ABasa08) and [Vansh Chauhan](https://github.com/itsvchauhan)
