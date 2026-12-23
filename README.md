<p align="center">
  <img src="docs/banner.svg" alt="A 249 dollar fare for 12,500 miles works out to 1.99 cents a mile" width="100%">
</p>

> Built with a team during the HUVTSP Rove internship. This is my fork of the [original repo](https://github.com/TerminalX3/Rove_x3t-Internship). I worked on the gift card calculator and cheaper routing experiments.

Airline miles can be worth very different amounts depending on how you spend them. This app compares flights, hotels and gift cards, then ranks them by how many cents you get for each mile.

```
value per mile = cash price ÷ miles needed × 100
```

## What's inside

```mermaid
flowchart LR
  You[Miles balance<br/>and trip] --> O[Optimizer]
  O --> F[Flights]
  O --> H[Hotels]
  O --> G[Gift cards]
  F & H & G --> R[Ranked by<br/>cents per mile]
```

| File | What it does |
| --- | --- |
| [`main/app.py`](main/app.py) | Streamlit app with search, charts, a map and a savings calculator |
| [`main/algorithm.py`](main/algorithm.py) | Works out and ranks the value of each option |
| [`main.py`](main.py) | Collects flight offers from the Amadeus API into CSV and SQLite |
| [`main/unused.py`](main/unused.py) | Experiments with synthetic routing and hidden-city fares |

## Run it

```bash
cd main
pip install -r requirements.txt
streamlit run app.py
```

The app uses sample flight and hotel prices, so results are for demonstration, and each search has a built-in delay of about 20 seconds. Hotel search and the flight data collector used Amadeus's self-service API, which shut down in July 2026, so live lookups no longer work.

The flight data collector has [its own guide](docs/DATA_COLLECTOR.md).

## Team

[Sumedh K.](https://github.com/TerminalX3), [ABasa08](https://github.com/ABasa08) and [Vansh Chauhan](https://github.com/itsvchauhan), for the HUVTSP Rove internship
