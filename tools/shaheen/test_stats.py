import unittest
import xml.etree.ElementTree as ET
from update_stats import svg

class RendererTests(unittest.TestCase):
    def test_placeholder(self):
        result=svg()
        ET.fromstring(result)
        self.assertIn("Awaiting first successful refresh",result)
        self.assertIn("unavailable",result)
    def test_genuine_values(self):
        cal={"totalContributions":3,"weeks":[{"contributionDays":[{"date":"2026-12-21","weekday":1,"contributionCount":3,"contributionLevel":"SECOND_QUARTILE"}]}]}
        result=svg({"public_repos":6,"followers":2},cal,"test")
        ET.fromstring(result)
        self.assertIn("2026-12-21: 3 contributions",result)
        self.assertIn("#18865a",result)
    def test_missing_calendar(self):
        result=svg({"public_repos":10,"followers":4})
        self.assertIn("Contribution calendar unavailable",result)

if __name__=="__main__":
    unittest.main()
