import unittest
from link_previews import good_text, looks_cut, share_title


class LinkPreviewTests(unittest.TestCase):
    def test_cut_last_sentence_is_dropped(self):
        self.assertEqual(good_text('x', 'A farm park near Bude with pitches. It offers.'), 'A farm park near Bude with pitches.')

    def test_whole_text_is_kept(self):
        text = 'A campsite near Croyde. It opens from May.'
        self.assertEqual(good_text('x', text), text)

    def test_westward_ho_is_not_a_sentence_end(self):
        text = "Browse the county's main surf beaches, all the way from Saunton Sands and busy Westward Ho! to Challaborough."
        self.assertFalse(looks_cut(text))

    def test_notes_to_ourselves_are_rewritten(self):
        text = good_text('x', 'Send a Surfbooker accommodation enquiry about No 48, listed for trips based around Saltburn. No external booking links or unconfirmed availability.')
        self.assertEqual(text, 'No 48 is a place to stay for trips to Saltburn. See where it is and the beaches nearby.')

    def test_cut_text_is_caught(self):
        self.assertTrue(looks_cut('A family campsite with views.' * 4 + ' Many pitches have.'))

    def test_share_title_has_no_branding(self):
        self.assertEqual(share_title('The Mermaid, St Ives | Surfbooker'), 'The Mermaid, St Ives')
        self.assertEqual(share_title('No 48, Saltburn: Rooms, Location & Nearby Surf'), 'No 48, Saltburn')


if __name__ == '__main__':
    unittest.main()
