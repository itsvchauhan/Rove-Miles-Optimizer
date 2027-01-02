'''Run with: python -m unittest discover tests'''

import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'main'))

from algorithm import RedemptionOptimizer
from conversion import TRANSFER_RATIOS, rank_ways_to_pay, rove_miles_needed


class ConversionTest(unittest.TestCase):
    def test_ratios(self):
        self.assertEqual(rove_miles_needed('JetBlue TrueBlue', 30000), 30000)
        self.assertEqual(rove_miles_needed('ALL Accor', 10000), 15000)
        self.assertEqual(len(TRANSFER_RATIOS), 22)

    def test_bonus_means_fewer_miles(self):
        bonus = {'Japan Airlines Mileage Bank': 0.5}
        self.assertEqual(rove_miles_needed('Japan Airlines Mileage Bank', 60000, bonus), 40000)
        self.assertEqual(rove_miles_needed('Qantas Frequent Flyer', 60000, bonus), 60000)

    def test_minimum_transfer(self):
        self.assertEqual(rove_miles_needed('Aeromexico Rewards', 500), 2000)


class RankingTest(unittest.TestCase):
    AWARDS = [
        {'program': 'Qatar Airways Privilege Club', 'points': 25000, 'taxes': 200.0},
        {'program': 'Air Canada Aeroplan', 'points': 30000, 'taxes': 50.0},
    ]

    def test_taxes_can_beat_fewer_miles(self):
        ways = rank_ways_to_pay(600, self.AWARDS, 100000, 1.4)
        self.assertEqual([way['program'] for way in ways],
                         ['Air Canada Aeroplan', 'Qatar Airways Privilege Club', 'Book with Rove'])
        self.assertAlmostEqual(ways[0]['cpm'], 1.8333, places=3)
        self.assertAlmostEqual(ways[1]['cpm'], 1.6, places=3)

    def test_bonus_can_change_the_winner(self):
        ways = rank_ways_to_pay(600, self.AWARDS, 100000, 1.4, {'Qatar Airways Privilege Club': 0.5})
        self.assertEqual(ways[0]['program'], 'Qatar Airways Privilege Club')

    def test_drops_what_you_cannot_afford_or_should_not_buy(self):
        ways = rank_ways_to_pay(600, self.AWARDS, 26000, 1.4)
        self.assertEqual([way['program'] for way in ways], ['Qatar Airways Privilege Club'])
        self.assertEqual(rank_ways_to_pay(150, self.AWARDS[:1], 26000, 1.4)[0]['program'], 'Book with Rove')


class OptimizerTest(unittest.TestCase):
    @patch('algorithm.time.sleep')
    @patch('algorithm.random.sample', lambda options, count: options)
    def test_full_search(self, _):
        result = RedemptionOptimizer().optimize_redemption(
            100000, 'JFK', 'LAX', '2027-05-01', 'New York', '2027-05-01', '2027-05-03')
        counts = result['detailed_analysis']
        self.assertEqual((counts['flight_options'], counts['hotel_options']), (10, 12))

        best = result['best_overall_recommendation']
        self.assertEqual(best['type'], 'flight')
        self.assertLess(best['cpm'], 10)
        for option in result['top_options_by_category']['flights']:
            scores = [way['cpm'] for way in option['ways_to_pay']]
            self.assertEqual(scores, sorted(scores, reverse=True))
            self.assertEqual(option['cpm'], scores[0])

    @patch('algorithm.time.sleep')
    def test_no_miles(self, _):
        result = RedemptionOptimizer().optimize_redemption(0, 'JFK', 'LAX', '2027-05-01')
        self.assertIsNone(result['best_overall_recommendation'])


if __name__ == '__main__':
    unittest.main()
