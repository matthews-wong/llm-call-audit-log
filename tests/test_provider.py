import unittest

from llmaudit.provider import FakeProvider, Request

REQUEST = Request(model="m", prompt="hi")


class FakeProviderTest(unittest.TestCase):
    def test_replies_in_script_order(self):
        provider = FakeProvider(["a", "b"])
        self.assertEqual([provider.complete(REQUEST).text, provider.complete(REQUEST).text], ["a", "b"])

    def test_raises_a_scripted_exception(self):
        provider = FakeProvider([TimeoutError("slow")])
        with self.assertRaises(TimeoutError):
            provider.complete(REQUEST)

    def test_exhausted_script_names_the_call_number(self):
        provider = FakeProvider([])
        with self.assertRaisesRegex(IndexError, "call 1 has none"):
            provider.complete(REQUEST)


if __name__ == "__main__":
    unittest.main()
