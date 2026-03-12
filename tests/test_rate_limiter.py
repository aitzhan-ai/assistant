import unittest

from assistant.rate_limiter import TokenBucket


class TokenBucketTests(unittest.TestCase):
    def test_refill_respects_capacity(self) -> None:
        bucket = TokenBucket(capacity=10, refill_rate=4, tokens=1, last_refill_ts=0)

        bucket.refill(now_ts=10)

        self.assertEqual(bucket.tokens, 10)

    def test_consume_rejects_non_positive_amount(self) -> None:
        bucket = TokenBucket(capacity=10, refill_rate=2, tokens=10, last_refill_ts=0)

        with self.assertRaises(ValueError):
            bucket.try_consume(amount=0, now_ts=1)

    def test_clock_skew_does_not_reduce_tokens(self) -> None:
        bucket = TokenBucket(capacity=10, refill_rate=2, tokens=5, last_refill_ts=100)

        consumed = bucket.try_consume(amount=3, now_ts=95)

        self.assertTrue(consumed)
        self.assertEqual(bucket.tokens, 2)
        self.assertEqual(bucket.last_refill_ts, 100)


if __name__ == "__main__":
    unittest.main()
