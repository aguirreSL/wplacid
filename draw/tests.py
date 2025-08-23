from django.test import TestCase, Client


class DrawSmokeTests(TestCase):
	def setUp(self):
		self.client = Client()

	def test_index_loads(self):
		"""Basic smoke test: index page returns 200"""
		resp = self.client.get('/')
		self.assertIn(resp.status_code, (200, 302))

