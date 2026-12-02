# Invalid amounts

The invalid_amount rule rejects negative values, NaN, infinity, more than two decimal places, and amounts above 1,000,000,000 USD. All demo amounts are USD, including orders placed in other countries. Gold sums integer cents to avoid floating point rounding.

Inspect the original source record using its event key with an authorized operator. Confirm currency and decimal conventions at the source, correct the amount, and re-ingest with a newer updated_at timestamp. Never replace an invalid amount with zero silently. Invalid updates preserve the last valid Silver version and remain in Bronze with a quality issue.
