"""Real rendering contracts for the targeted visual changes, with sample data only."""
import unittest
from community_presentation import rank_leaders


class UIPolishTests(unittest.TestCase):
    def test_public_shared_rankings_keep_real_ties(self):
        people = [dict(username='First', points=100), dict(username='Second', points=100),
                  dict(username='Third', points=40)]
        self.assertEqual([row['rank'] for row in rank_leaders(people)], [1, 1, 3])


if __name__=='__main__':unittest.main()
