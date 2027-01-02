import unittest
from stay_links import add_stay_links

NAME = 'accommodation/stays/example/index.html'

def page(answer, extra=''):
    return ('<main>' + extra + f'<h3>Can I bring a dog?</h3><p>{answer}</p>'
            '<section class="accommodation-section property-enquiry-section" id="enquiry">'
            '<input name="destination" value="Crantock Beach"></section></main>')

class StayLinks(unittest.TestCase):
    def check(self, text):
        done = add_stay_links(NAME, text)
        self.assertEqual(add_stay_links(NAME, done), done)
        self.assertEqual(done.count('href="/accommodation/dog-friendly/newquay/"'), 1)
        return done

    def test_dogs_taken(self):
        done = self.check(page('Yes. Dogs are welcome.'))
        self.assertIn('welcome. See more <a href="/accommodation/dog-friendly/newquay/">', done)
        self.assertIn('href="/accommodation/crantock-beach/"', done)
        self.assertIn('href="/food-drink/crantock/"', done)

    def test_dogs_refused(self):
        done = self.check(page('No. Pets are not accepted.'))
        self.assertIn('<p>No. Pets are not accepted.</p>', done)
        self.assertIn('Bringing a dog?', done)

    def test_no_second_link_to_the_same_page(self):
        done = self.check(page('Yes.', '<a href="/accommodation/cornwall/">Cornwall</a>'))
        self.assertEqual(done.count('href="/accommodation/cornwall/"'), 1)

    def test_other_pages_untouched(self):
        self.assertEqual(add_stay_links('guides/crantock/index.html', page('Yes.')), page('Yes.'))

if __name__ == '__main__':
    unittest.main()
