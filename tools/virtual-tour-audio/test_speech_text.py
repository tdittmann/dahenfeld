import unittest

from speech_text import normalize, paragraphs


class SpeechTextTest(unittest.TestCase):
    def test_normalize(self):
        cases = {
            "kehrte am 17.07.1893 das Leben": "kehrte am siebzehnten Juli achtzehnhundertdreiundneunzig das Leben",
            "Seit dem 14./15.08.1982 laden": "Seit dem vierzehnten und fünfzehnten August neunzehnhundertzweiundachtzig laden",
            "war der 26.06.1950.": "war der sechsundzwanzigste Juni neunzehnhundertfünfzig.",
            "um 3.15 Uhr, das": "um drei Uhr fünfzehn, das",
            "früh 7.00 nach": "früh sieben Uhr nach",
            "im 14., 15. und 16. Jahrhundert": "im vierzehnten, fünfzehnten und sechzehnten Jahrhundert",
            "auf das 15. oder 16. Jahrhundert": "auf das fünfzehnte oder sechzehnte Jahrhundert",
            "weit ins 20. Jahrhundert": "weit ins zwanzigste Jahrhundert",
            "vom 2. auf den 3. April 1919": "vom zweiten auf den dritten April neunzehnhundertneunzehn",
            "1758/59 errichtet": "siebzehnhundertachtundfünfzig neunundfünfzig errichtet",
            "Kilianstraße 16. Pläne": "Kilianstraße sechzehn. Pläne",
            "Ecke Oststraße/Bergstraße stand": "Ecke Oststraße, Bergstraße stand",
            "Restauration z. goldnen Faß": "Restauration zum goldnen Faß",
            "Das gab es z. B. hier": "Das gab es zum Beispiel hier",
            "1.050 m² große": "eintausendfünfzig Quadratmeter große",
            "Die 9,30 Meter": "Die neun Komma drei Meter",
            "Schuster (1799–1859) war": "Schuster, siebzehnhundertneunundneunzig bis achtzehnhundertneunundfünfzig, war",
        }
        for source, spoken in cases.items():
            with self.subTest(source):
                self.assertEqual(normalize(source), spoken)

    def test_paragraphs(self):
        self.assertEqual(paragraphs("<p>Die <b>alte</b>\n Kirche</p>\n<p>&nbsp;</p><p>Ho<i>f</i></p>"),
                         ["Die alte Kirche", "Hof"])


if __name__ == "__main__":
    unittest.main()
