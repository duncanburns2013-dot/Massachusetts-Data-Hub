"""The newest year a home-sales series may show.

January to March stay on last year. A 2027 column on 1 January 2027 would be a 12-month
window of 2026 sales beside calendar 2026 (reads as "prices flat"), or a "2027 YTD"
median of three sales. update-price-distribution.js carries the same rule."""
import datetime


def sales_year(today: datetime.date) -> int:
    return today.year if today.month >= 4 else today.year - 1


if __name__ == "__main__":
    for d, want in (("2026-12-31", 2026), ("2027-01-01", 2026), ("2027-03-31", 2026), ("2027-04-01", 2027)):
        assert sales_year(datetime.date.fromisoformat(d)) == want, d
    print("PASS")
