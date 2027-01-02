'''
Turns airline and hotel points into Rove miles, so every option can be compared
in the same currency.

Transfer ratios are from Rove's website, checked January 2027. The award prices
further down are made up. To see both working, run:

    python conversion.py
'''

import math
from typing import Dict, List, Optional

# Rove miles needed for 1 point in each program
TRANSFER_RATIOS = {
    'Aeromexico Rewards': 1.0,
    'Air Canada Aeroplan': 1.0,
    'Air France-KLM Flying Blue': 1.0,
    'Air India Maharaja Club': 1.0,
    'ALL Accor': 1.5,
    'Cathay Pacific Asia Miles': 1.0,
    'Copa ConnectMiles': 1.0,
    'Etihad Guest': 1.0,
    'Finnair Plus': 1.0,
    'Frontier Miles': 1.0,
    'Hainan Fortune Wings Club': 1.0,
    'Japan Airlines Mileage Bank': 1.0,
    'JetBlue TrueBlue': 1.0,
    'Lufthansa Miles & More': 1.0,
    'Qantas Frequent Flyer': 1.0,
    'Qatar Airways Privilege Club': 1.0,
    'SAS EuroBonus': 1.0,
    'Thai Royal Orchid Plus': 1.0,
    'Turkish Miles&Smiles': 1.0,
    'Vietnam Airlines Lotusmiles': 1.0,
    'Virgin Atlantic Flying Club': 1.0,
    'Virgin Red': 1.0,
}

# Short-term offers, e.g. {'Japan Airlines Mileage Bank': 0.50} for 50% extra points
TRANSFER_BONUSES = {}

# Rove won't transfer less than this
MIN_TRANSFER = 2000

# Booking a flight straight through Rove gives about 1.4 cents per mile
ROVE_FLIGHT_CPM = 1.4


def rove_miles_needed(program: str, points: int, bonuses: Optional[Dict[str, float]] = None) -> int:
    """Rove miles to transfer to end up with this many points."""
    bonuses = TRANSFER_BONUSES if bonuses is None else bonuses
    miles = points * TRANSFER_RATIOS[program] / (1 + bonuses.get(program, 0))
    # round first, so 40000.000000001 doesn't become 40001
    return max(MIN_TRANSFER, math.ceil(round(miles, 6)))


def value_per_mile(cash_price: float, taxes: float, rove_miles: int) -> float:
    """Cents each Rove mile is worth, after the taxes you still pay in cash."""
    if rove_miles <= 0:
        return 0
    return (cash_price - taxes) / rove_miles * 100


def book_with_rove(cash_price: float, cpm: float) -> Dict:
    """Pay with Rove miles directly, assuming they cover the whole price, taxes included."""
    miles = math.ceil(round(cash_price / (cpm / 100), 6))
    return {
        'program': 'Book with Rove',
        'points': miles,
        'rove_miles': miles,
        'taxes': 0.0,
        'cpm': value_per_mile(cash_price, 0, miles)
    }


def rank_ways_to_pay(cash_price: float, awards: List[Dict], user_miles: int, rove_cpm: float,
                     bonuses: Optional[Dict[str, float]] = None) -> List[Dict]:
    """Every way to pay that the user can afford, best value per Rove mile first.

    Each award is {'program', 'points', 'taxes'}.
    """
    ways = [book_with_rove(cash_price, rove_cpm)]
    for award in awards:
        miles = rove_miles_needed(award['program'], award['points'], bonuses)
        ways.append({
            'program': award['program'],
            'points': award['points'],
            'rove_miles': miles,
            'taxes': award['taxes'],
            'cpm': value_per_mile(cash_price, award['taxes'], miles)
        })

    ways = [way for way in ways if way['rove_miles'] <= user_miles and way['cpm'] > 0]
    return sorted(ways, key=lambda way: way['cpm'], reverse=True)


# ---- Sample award prices ----

# Programs that can book each airline in the sample flights
PROGRAMS_BY_AIRLINE = {
    'DL': ['Aeromexico Rewards', 'Air France-KLM Flying Blue', 'SAS EuroBonus',
           'Vietnam Airlines Lotusmiles', 'Virgin Atlantic Flying Club'],
    'AA': ['Cathay Pacific Asia Miles', 'Etihad Guest', 'Finnair Plus', 'Japan Airlines Mileage Bank',
           'Qantas Frequent Flyer', 'Qatar Airways Privilege Club'],
    'AS': ['Cathay Pacific Asia Miles', 'Finnair Plus', 'Japan Airlines Mileage Bank',
           'Qantas Frequent Flyer', 'Qatar Airways Privilege Club'],
    'UA': ['Air Canada Aeroplan', 'Air India Maharaja Club', 'Copa ConnectMiles', 'Lufthansa Miles & More',
           'Thai Royal Orchid Plus', 'Turkish Miles&Smiles'],
    'B6': ['JetBlue TrueBlue'],
}

# Made-up prices: how each program compares with the award chart, then the
# taxes on a flight inside one region and on an international one
SAMPLE_PROGRAM_PRICES = {
    'Aeromexico Rewards': (1.20, 15, 180),
    'Air Canada Aeroplan': (1.00, 35, 70),
    'Air France-KLM Flying Blue': (1.10, 6, 210),
    'Air India Maharaja Club': (0.95, 10, 120),
    'Cathay Pacific Asia Miles': (1.05, 6, 150),
    'Copa ConnectMiles': (1.15, 6, 60),
    'Etihad Guest': (1.10, 6, 110),
    'Finnair Plus': (0.95, 12, 190),
    'Japan Airlines Mileage Bank': (0.90, 6, 220),
    'JetBlue TrueBlue': (1.25, 6, 90),
    'Lufthansa Miles & More': (1.40, 20, 400),
    'Qantas Frequent Flyer': (1.15, 10, 230),
    'Qatar Airways Privilege Club': (1.00, 6, 200),
    'SAS EuroBonus': (1.10, 8, 130),
    'Thai Royal Orchid Plus': (1.30, 15, 160),
    'Turkish Miles&Smiles': (0.80, 6, 280),
    'Vietnam Airlines Lotusmiles': (1.30, 10, 140),
    'Virgin Atlantic Flying Club': (0.90, 6, 250),
}

# Accor takes a fixed amount off the bill for each point (about 2 euro cents)
ACCOR_DOLLARS_PER_POINT = 0.022


def sample_flight_awards(airline: str, chart_price: int, international: bool) -> List[Dict]:
    """What each program would charge for this flight. Made-up prices."""
    awards = []
    for program in PROGRAMS_BY_AIRLINE.get(airline, []):
        multiplier, regional_taxes, international_taxes = SAMPLE_PROGRAM_PRICES[program]
        awards.append({
            'program': program,
            'points': int(round(chart_price * multiplier)),
            'taxes': float(international_taxes if international else regional_taxes)
        })
    return awards


def hotel_awards(chain: str, cash_price: float) -> List[Dict]:
    """Accor is the only hotel chain Rove transfers to."""
    if chain != 'ACCOR':
        return []
    return [{'program': 'ALL Accor', 'points': math.ceil(cash_price / ACCOR_DOLLARS_PER_POINT), 'taxes': 0.0}]


def main():
    print("10,000 Rove miles become:")
    for program, ratio in TRANSFER_RATIOS.items():
        print(f"  {int(10000 / ratio):>6,}  {program}")

    print("\nA $512 Delta business class ticket, with made-up award prices:")
    for way in rank_ways_to_pay(512, sample_flight_awards('DL', 25000, False), 100000, ROVE_FLIGHT_CPM):
        print(f"  {way['cpm']:.2f} cents per mile  {way['rove_miles']:>6,} Rove miles + ${way['taxes']:.2f}  {way['program']}")


if __name__ == "__main__":
    main()
