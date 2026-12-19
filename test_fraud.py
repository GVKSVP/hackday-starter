"""Checks for the parts that use no AI. Run: python test_fraud.py"""

from datetime import datetime, timedelta

import fraud
from evaluate import CASES
from fraud import _dates_in, _fix_sms_date, _said_time, cross_check, hide_sensitive, rupees, total_loss

T = datetime(2026, 12, 19, 14, 0)

# (secret, text) that must be hidden, and (value, text) that must stay
LEAKS = [("482913",s) for s in ["My OTP is 482913, and then money went","I told him the OTP, it was 482913","OTP was shared: 482913","I gave the OTP to him 482913",
"482913 is SECRET OTP for txn of INR 9000.00 at AMAZON","482913 is your NetBanking OTP","482913 is the One-Time Password (OTP)","482913 is your verification code","OTP for transaction of Rs 9000 at FLIPKART is 482913","Your OTP for UPI registration is 482913. Do not share","Use OTP 482913 to login","Dear Customer, 482913 is your One Time Password",
"ఓటీపీ 482913, తర్వాత డబ్బు పోయింది","ఓటీపీ చెప్పాను 482913","నా ఓటీపీ 482913 చెప్పాను","482913 అనే ఓటీపీ చెప్పాను","482913 నా ఓటీపీ","ఓ టి పి 482913","ओटीपी बताया 482913","मेरा ओटीपी 482913 था","मैंने 482913 ओटीपी बता दिया","482913 मेरा ओटीपी है","ओ टी पी 482913","OTP bataya 482913","O.T.P 482913","OTP (482913)","OTP 482-913","OTP 482 913","one time code 482913"]]
LEAKS += [("1234","my PIN is 1234, he asked"),("1234","UPI PIN 1234,"),("1234","I entered 1234 as PIN"),("1234","I entered 1234 as my UPI PIN"),("1234","mera pin 1234 hai"),("1234","నా పిన్ నెంబర్ 1234"),("123","సీవీవీ 123"),("123","CVV number is 123, expiry 05/28"),
("ravi@99","my password ravi@99"),("ravi@99","పాస్‌వర్డ్ ravi@99"),("ravi@99","पासवर्ड ravi@99 है"),("ravi@99","password was ravi@99"),
("234567890123","my Aadhaar number is 234567890123"),("234567890123","ఆధార్ 234567890123"),("234567890123","आधार 234567890123"),
("123456789012","ఖాతా నంబర్ 123456789012"),("123456789012","खाता नंबर 123456789012"),("123456789012","account no - 123456789012"),("123456789012","account number was 123456789012"),("123456789012","A/C No.123456789012"),("3782 822463 10005","card 3782 822463 10005")]
KEEPS = [("5000","I entered my UPI PIN 5000 rupees were debited"),("5000","I entered PIN. 5000 went"),("24500","after OTP 24500 was gone"),("25000","Rs 25000 OTP fraud"),("5000","పిన్ 5000 పోయాయి"),("5000","Rs 5000 password scam"),
("5012345678901234","Paid Rs 500 Txn ID 5012345678901234"),("202612191112345678","Paytm txn id 202612191112345678"),("T2612191410123456789012","PhonePe T2612191410123456789012"),("4123 4567 8901","Transaction ID: 4123 4567 8901"),("9876543210","caller 9876543210"),("N353261234567890","NEFT UTR N353261234567890"),("412345678901","A/c XX1234 debited Ref No 412345678901"),("HDFC0001234","IFSC HDFC0001234")]


def pay(source, amount, minute=None, txn_id=None, bank=None):
    when = None if minute is None else T + timedelta(minutes=minute)
    date = when.date() if when else None
    return dict(source=source, amount=amount, when=when, date=date, txn_id=txn_id, bank=bank, payee=None)


def statuses(result):
    return [(p["amount"], p["status"]) for p in result]


def test_hide():
    for secret, text in [
        ("4321", "my OTP is 4321"), ("998877", "998877 is your OTP"), ("1234", "PIN: 1234"),
        ("4321", "నా పిన్ 4321"), ("4321", "मेरा ओटीपी था 4321"), ("hunter2", "password is hunter2"),
        ("4111 1111", "card 4111 1111 1111 1111"), ("4111111111111111", "4111111111111111"),
        ("2345 6789", "aadhaar 2345 6789 0123"), ("123456789", "account number 123456789012"),
    ]:
        assert secret not in hide_sensitive(text), (text, hide_sensitive(text))
    for text in ["Rs 5000 was gone after I entered my PIN", "I entered my PIN and ₹5000 went",
                 "UPI Ref 412345678901", "₹25,000 OTP fraud", "PIN ₹5,000", "A/c XX1234 debited"]:
        assert hide_sensitive(text) == text, (text, hide_sensitive(text))


def test_cross_check():
    story = [pay("story", 25000, 15), pay("story", 5000, 31)]
    sms = [pay("sms", 24500, 14, "A1"), pay("sms", 10000, 19, "A2")]
    assert statuses(cross_check(story, sms)) == [
        (24500, "amount_differs"), (10000, "not_in_story"), (5000, "story_only")]
    # SMS and screenshot of one payment count once; two equal payments count twice
    shot = [pay("screenshot", 24500, 14, "A1"), pay("screenshot", 10000, 20)]
    assert len(cross_check([], sms + shot)) == 2
    assert len(cross_check([], [pay("sms", 500, 1, "X"), pay("sms", 500, 2, "Y")])) == 2
    # A stated total is not an extra payment
    for args in [([pay("story", 34500)], sms, None), ([], sms, 34500)]:
        assert statuses(cross_check(*args)) == [(24500, "match"), (10000, "match")]
    # Evidence wins for the ID; unrelated amounts aren't forced together
    assert cross_check([pay("story", 24500)], sms)[0]["txn_id"] == "A1"
    assert len(cross_check([pay("story", 900, 600)], sms)) == 3
    assert cross_check([], []) == []


def test_said_time():
    assert _said_time(datetime(2026, 12, 19, 14, 5), "it went at 2:05 PM")
    assert _said_time(datetime(2026, 12, 19, 14, 5), "at 14:05")
    assert not _said_time(datetime(2026, 12, 19, 14, 5), "at 12:05 or 2:055")


def test_sms_dates():
    day = datetime(2026, 12, 19).date()
    for text in ["on 19-12-26 14:10", "19/12/2026", "19-Dec-26", "19Dec26", "19 Dec 2026, 02:10 PM",
                 "19-12-26:14:10", "2026-12-19:15:00:00", "19 Dec'26", "19th Dec 2026"]:
        assert _dates_in(text) == {day}, (text, _dates_in(text))
    # Account numbers, amounts and references must not look like dates
    for _, messages, _, _ in CASES:
        for message in messages:
            assert _dates_in(message) == ({day} if "19-12-26" in message else set()), message
    assert _dates_in("A/c XX1234 Rs 41,207.00 Bal 12,05.26 Ref 900000000001 at 14:10") == set()
    text = "Rs 500 debited on 18-12-26 14:10 Ref 900000000001\nRs 700 debited on 19-12-26 15:00 Ref 900000000002"
    wrong = dict(txn_id="900000000002", when=datetime(2019, 12, 26, 15, 0), date=None)
    _fix_sms_date(wrong, text, only_one=False)
    assert wrong["when"] == datetime(2026, 12, 19, 15, 0)


def test_hide_review_cases():
    for secret, text in LEAKS:
        hidden = hide_sensitive(text)
        assert secret not in hidden and not (secret == "482913" and "913" in hidden), (text, hidden)
    for value, text in KEEPS:
        assert value in hide_sensitive(text), (text, hide_sensitive(text))


def test_one_payment_counted_once():
    # Bank and app show different IDs for one payment
    one = cross_check([], [pay("sms", 5000, 10, "412345678901"), pay("screenshot", 5000, 10, "T2612191410")])
    assert len(one) == 1 and one[0]["txn_id"] == "412345678901 / T2612191410"
    # Two SMS and two screenshots are still two payments
    two = [pay("sms", 500, 1, "S11111"), pay("sms", 500, 2, "S22222"),
           pay("screenshot", 500, 1, "P11111"), pay("screenshot", 500, 2, "P22222")]
    assert len(cross_check([], two)) == 2
    # 2:10 read as 02:10 is still the same payment, but a week apart is not
    assert statuses(cross_check([pay("story", 5000, -710)], [pay("sms", 5000, 10)])) == [(5000, "match")]
    assert len(cross_check([pay("story", 5000, -7 * 1440)], [pay("sms", 5000, 10)])) == 2


def with_ai(reply, function, *args):
    """Run a reading function with a made-up AI reply."""
    real, fraud.ask_text_json = fraud.ask_text_json, lambda prompt, system: reply
    try:
        return function(*args)
    finally:
        fraud.ask_text_json = real


def test_reading_dates():
    midnight = datetime(2026, 12, 20, 0, 20)
    for date in (None, "2026-12-20"):
        late = with_ai({"payments": [{"amount": 900, "date": date, "time": "23:42"}], "events": 5},
                       fraud.read_story, "900 went at 11:42 PM", midnight)
        assert late["payments"][0]["when"] == datetime(2026, 12, 19, 23, 42)
    # An SMS with a date but no time keeps its date
    text = "Rs 500 debited on 18/12/26 Ref 900000000001"
    sms = with_ai({"payments": [{"amount": "Rs. 500.00", "date": "2026-12-26", "txn_id": "900000000001"}]},
                  fraud.read_sms, text, T)
    assert (sms[0]["amount"], sms[0]["when"], str(sms[0]["date"])) == (500, None, "2026-12-18")
    # Placeholder IDs are dropped
    sms = with_ai({"payments": [{"amount": 500, "txn_id": "N/A"}]}, fraud.read_sms, "Rs 500 paid, ref N/A", T)
    assert sms[0]["txn_id"] is None
    # An event takes the payment's day
    story = with_ai({"payments": [{"amount": 900, "date": "2026-12-18", "time": "14:10"}],
                     "events": [{"time": "13:00", "text": "Got a call"}]},
                    fraud.read_story, "Yesterday at 1:00 PM I got a call. At 2:10 PM 900 went.", T)
    assert story["events"][0]["when"] == datetime(2026, 12, 18, 13, 0)


def test_money():
    assert [rupees(x) for x in (500, 24500, 100000, 12345678.5)] == [
        "₹500", "₹24,500", "₹1,00,000", "₹1,23,45,678.50"]
    assert total_loss([dict(amount=10, is_fraud=True), dict(amount=5, is_fraud=None)]) == 10


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok", name)
