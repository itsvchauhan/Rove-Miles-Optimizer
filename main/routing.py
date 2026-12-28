'''
Synthetic routing and hidden city ticketing.

Both searches take any client that works like Amadeus's flight offers search.
Amadeus closed its self-service API in July 2026, so run this file on its own
to try them with sample fares:

    python routing.py
'''

from datetime import datetime, timedelta
from types import SimpleNamespace
from typing import Dict, List

# airports to try as a stop (synthetic routing) or as a further city (hidden city)
STOPOVERS = ['JFK', 'LHR', 'CDG', 'YYZ', 'FRA', 'DXB', 'AMS', 'ORD', 'BCN', 'EWR', 'MUC']

# separate tickets mean checking in again, so leave time between the two flights
MIN_CONNECTION = timedelta(hours=2)


def search_offers(amadeus, origin: str, destination: str, departure_date: str) -> List[Dict]:
    """Get one-way flight offers. Returns an empty list if the search fails."""
    try:
        response = amadeus.shopping.flight_offers_search.get(
            originLocationCode=origin,
            destinationLocationCode=destination,
            departureDate=departure_date,
            adults=1,
            max=10
        )
        return response.data
    except Exception as e:
        print(f"Error fetching flights {origin} -> {destination}: {e}")
        return []


def get_cabin(offer: Dict) -> str:
    return offer['travelerPricings'][0]['fareDetailsBySegment'][0].get('cabin', 'ECONOMY')


def find_synthetic_routes(amadeus, origin: str, destination: str, departure_date: str,
                          stopovers: List[str] = STOPOVERS,
                          min_connection: timedelta = MIN_CONNECTION) -> List[Dict]:
    """Pair two separate tickets through each stop, cheapest total first."""
    flights = []

    for stop in stopovers:
        if stop in (origin, destination):
            continue

        # Leg 1: origin -> stop
        leg1_offers = search_offers(amadeus, origin, stop, departure_date)
        if not leg1_offers:
            continue

        # Leg 2: stop -> destination
        leg2_offers = search_offers(amadeus, stop, destination, departure_date)

        for offer1 in leg1_offers:
            for offer2 in leg2_offers:
                try:
                    itinerary1 = offer1['itineraries'][0]
                    itinerary2 = offer2['itineraries'][0]

                    # Both times are local to the stop, so they can be compared directly
                    leg1_arrival = datetime.fromisoformat(itinerary1['segments'][-1]['arrival']['at'])
                    leg2_departure = datetime.fromisoformat(itinerary2['segments'][0]['departure']['at'])
                    if leg2_departure < leg1_arrival + min_connection:
                        continue

                    # Prices can only be added up in the same currency
                    currency = offer1['price']['currency']
                    if offer2['price']['currency'] != currency:
                        continue

                    airline1 = itinerary1['segments'][0]['carrierCode']
                    airline2 = itinerary2['segments'][0]['carrierCode']
                    flights.append({
                        'price': round(float(offer1['price']['total']) + float(offer2['price']['total']), 2),
                        'currency': currency,
                        'airline': f"{airline1} & {airline2}",
                        'duration': f"{itinerary1['duration']} + {itinerary2['duration']}",
                        'cabin': get_cabin(offer2),
                        'stopover': stop
                    })
                except (KeyError, IndexError, ValueError) as e:
                    print(f"Skipping an incomplete offer through {stop}: {e!r}")

    return sorted(flights, key=lambda flight: flight['price'])


def find_hidden_city_flights(amadeus, origin: str, destination: str, departure_date: str,
                             final_destinations: List[str] = STOPOVERS) -> List[Dict]:
    """Find longer tickets that stop in the city you want, cheapest first."""
    flights = []

    for final_dest in final_destinations:
        if final_dest in (origin, destination):
            continue

        for offer in search_offers(amadeus, origin, final_dest, departure_date):
            try:
                segments = offer['itineraries'][0]['segments']

                # The last segment ends at final_dest, so only the ones before it are stops
                for i, segment in enumerate(segments[:-1]):
                    if segment['arrival']['iataCode'] == destination:
                        flown = segments[:i + 1]
                        flights.append({
                            'price': float(offer['price']['total']),
                            'currency': offer['price']['currency'],
                            'airline': segments[0]['carrierCode'],
                            'duration': ' + '.join(s['duration'] for s in flown),
                            'cabin': get_cabin(offer),
                            'final_destination': final_dest,
                            'skipped_flights': len(segments) - len(flown)
                        })
                        break
            except (KeyError, IndexError, ValueError) as e:
                print(f"Skipping an incomplete offer to {final_dest}: {e!r}")

    return sorted(flights, key=lambda flight: flight['price'])


# ---- Sample fares, in the same format as Amadeus ----

def sample_offer(price: float, airline: str, *segments) -> Dict:
    """Each segment is (from, departure time, to, arrival time, duration)."""
    return {
        'price': {'total': f"{price:.2f}", 'currency': 'USD'},
        'itineraries': [{
            'duration': segments[0][4] if len(segments) == 1 else 'PT6H30M',
            'segments': [{
                'departure': {'iataCode': start, 'at': departs},
                'arrival': {'iataCode': end, 'at': arrives},
                'carrierCode': airline,
                'duration': duration
            } for start, departs, end, arrives, duration in segments]
        }],
        'travelerPricings': [{'fareDetailsBySegment': [{'cabin': 'ECONOMY'} for _ in segments]}]
    }


class SampleAmadeus:
    """Stands in for the Amadeus client.

    The first group of fares is made up. The second group uses prices our team
    found in July 2025, with made-up airlines and flight times.
    """

    def __init__(self):
        self.shopping = SimpleNamespace(flight_offers_search=self)

    def get(self, originLocationCode, destinationLocationCode, departureDate, adults=1, max=10):
        day = departureDate
        next_day = (datetime.fromisoformat(day) + timedelta(days=1)).date().isoformat()
        offers = {
            ('JFK', 'LAX'): [sample_offer(420, 'AA', ('JFK', f'{day}T09:00:00', 'LAX', f'{day}T12:15:00', 'PT6H15M'))],
            ('JFK', 'ORD'): [sample_offer(210, 'UA', ('JFK', f'{day}T08:00:00', 'ORD', f'{day}T09:45:00', 'PT2H45M'))],
            ('ORD', 'LAX'): [sample_offer(250, 'AA', ('ORD', f'{day}T12:30:00', 'LAX', f'{day}T15:00:00', 'PT4H30M'))],
            ('JFK', 'YYZ'): [sample_offer(140, 'DL', ('JFK', f'{day}T07:30:00', 'YYZ', f'{day}T09:15:00', 'PT1H45M'))],
            ('YYZ', 'LAX'): [sample_offer(170, 'AC', ('YYZ', f'{day}T13:00:00', 'LAX', f'{day}T15:20:00', 'PT5H20M'))],
            ('BOS', 'ORD'): [sample_offer(320, 'UA', ('BOS', f'{day}T08:00:00', 'ORD', f'{day}T10:00:00', 'PT3H'))],
            ('BOS', 'YYZ'): [sample_offer(240, 'UA',
                                          ('BOS', f'{day}T08:00:00', 'ORD', f'{day}T10:00:00', 'PT3H'),
                                          ('ORD', f'{day}T11:00:00', 'YYZ', f'{day}T13:30:00', 'PT1H30M'))],

            # Prices from our July 2025 research
            ('LAX', 'LIS'): [sample_offer(501, 'AA', ('LAX', f'{day}T09:00:00', 'LIS', f'{next_day}T04:30:00', 'PT11H30M'))],
            ('LAX', 'EWR'): [sample_offer(62, 'UA', ('LAX', f'{day}T06:00:00', 'EWR', f'{day}T14:30:00', 'PT5H30M'))],
            ('EWR', 'LIS'): [sample_offer(228, 'TP', ('EWR', f'{day}T17:00:00', 'LIS', f'{next_day}T04:50:00', 'PT6H50M'))],
            ('DEN', 'IST'): [sample_offer(639, 'TK', ('DEN', f'{day}T08:00:00', 'IST', f'{next_day}T05:00:00', 'PT12H'))],
            ('DEN', 'MUC'): [sample_offer(402, 'TK',
                                          ('DEN', f'{day}T08:00:00', 'IST', f'{next_day}T05:00:00', 'PT12H'),
                                          ('IST', f'{next_day}T07:00:00', 'MUC', f'{next_day}T08:40:00', 'PT2H40M'))]
        }
        return SimpleNamespace(data=offers.get((originLocationCode, destinationLocationCode), [])[:max])


def compare(price: float, normal: float) -> str:
    if price < normal:
        return f"${price:.2f}, saves ${normal - price:.2f}"
    return f"${price:.2f}, no saving"


def show_synthetic(amadeus, origin: str, destination: str, day: str):
    normal = float(search_offers(amadeus, origin, destination, day)[0]['price']['total'])
    print(f"SYNTHETIC ROUTING: {origin} to {destination}, one normal ticket is ${normal:.2f}")
    for flight in find_synthetic_routes(amadeus, origin, destination, day):
        print(f"  Two tickets through {flight['stopover']} ({flight['airline']}): "
              f"{compare(flight['price'], normal)}")


def show_hidden_city(amadeus, origin: str, destination: str, day: str):
    normal = float(search_offers(amadeus, origin, destination, day)[0]['price']['total'])
    print(f"HIDDEN CITY: {origin} to {destination}, one normal ticket is ${normal:.2f}")
    for flight in find_hidden_city_flights(amadeus, origin, destination, day):
        print(f"  Ticket to {flight['final_destination']}, get off at {destination} ({flight['airline']}): "
              f"{compare(flight['price'], normal)}")


def main():
    amadeus = SampleAmadeus()
    day = '2027-05-01'

    print("Sample fares, not live prices\n")
    show_synthetic(amadeus, 'JFK', 'LAX', day)
    print()
    show_hidden_city(amadeus, 'BOS', 'ORD', day)

    print("\nPrices from our July 2025 research, with made-up airlines and times\n")
    show_synthetic(amadeus, 'LAX', 'LIS', day)
    print()
    show_hidden_city(amadeus, 'DEN', 'IST', day)


if __name__ == "__main__":
    main()
