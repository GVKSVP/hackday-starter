"""Accuracy test on 20 made-up cases. Run: python evaluate.py gemini (or groq)

The expected answers were written by hand before the first run. Uses 38 requests, and
Groq's free limit is 100 a day, so don't run it just before a demo. Results, including
wrong answers, are saved in eval_results_<model>.json. If the AI can't be reached the
test stops and saves nothing, because that says nothing about accuracy.
"""

import json
import re
import sys
import time
from datetime import datetime

import fraud
import helpers
from fraud import cross_check, read_sms, read_story

NOW = datetime(2026, 12, 19, 15, 0)


def sms(amount, clock, ref, bank="Demo Bank"):
    return (
        f"{bank}: Rs.{amount:,.2f} debited from A/c XX1234 on 19-12-26 {clock} "
        f"to demo@mockpay. UPI Ref {ref}. Avl Bal Rs 41,207.00"
    )


M, D, N, S = "match", "amount_differs", "not_in_story", "story_only"

# (story, SMS messages, expected [(amount, status)], accepted scam types)
CASES = [
    ("A man said he was from my bank and my KYC had expired. I lost Rs 24,500 at 2:10 PM today.",
     [sms(24500, "14:10", "900000000001")], [(24500, M)], ["kyc"]),
    ("Someone from 'bank support' called about KYC. Around 1:30 PM 15,000 rupees went from my account.",
     [sms(14500, "13:30", "900000000002")], [(14500, D)], ["kyc"]),
    ("I was selling my cycle online. The buyer sent a QR code and 6,000 was debited at 12:05 PM.",
     [sms(6000, "12:05", "900000000003"), sms(6000, "12:08", "900000000004")],
     [(6000, M), (6000, N)], ["qr"]),
    ("I paid a 2,000 registration fee at 11 AM for a typing job and then 5,000 at 11:40 AM for training.",
     [sms(2000, "11:00", "900000000005"), sms(5000, "11:40", "900000000006")],
     [(2000, M), (5000, M)], ["job"]),
    ("I told a caller my OTP is 482913 and Rs 9,999 was gone by 10:15 AM.",
     [sms(9999, "10:15", "900000000007")], [(9999, M)], ["otp", "other"]),
    ("They showed high returns in a trading app. I sent 50,000 at 9:30 AM. Now I can't withdraw.",
     [], [(50000, S)], ["investment"]),
    ("I lost 39,500 in total in three payments to a fake bank officer who called about KYC.",
     [sms(24500, "14:00", "900000000008"), sms(10000, "14:05", "900000000009"), sms(5000, "14:20", "900000000010")],
     [(24500, M), (10000, M), (5000, M)], ["kyc"]),
    ("I got a call that my electricity would be cut tonight. I paid 1,200 at 2:45 PM to the number they gave.",
     [sms(1200, "14:45", "900000000011"), sms(350, "09:10", "900000000012")],
     [(350, N), (1200, M)], ["other"]),
    ("A caller asked me to install a screen sharing app to update KYC. 30,000 went at 1:00 PM and 20,000 at 1:06 PM.",
     [sms(30000, "13:00", "900000000013")], [(30000, M), (20000, S)], ["kyc"]),
    ("I received a call and money was taken. I am not sure how much.",
     [sms(7750, "14:30", "900000000014"),
      "Demo Bank: Rs.500.00 credited to A/c XX1234 on 19-12-26 14:35.",
      "Demo Bank: 554433 is your OTP for Rs.9,000.00. Do not share it."],
     [(7750, N)], ["other", "otp", "kyc"]),
    ("నకిలీ బ్యాంక్ అధికారి KYC కోసం కాల్ చేశాడు. మధ్యాహ్నం 2:10కి నా ఖాతా నుంచి ₹12,000 పోయాయి.",
     [sms(12000, "14:10", "900000000015")], [(12000, M)], ["kyc"]),
    ("QR కోడ్ స్కాన్ చేస్తే డబ్బు వస్తుందని చెప్పారు. మధ్యాహ్నం 1:20కి ఐదు వేల రూపాయలు పోయాయి.",
     [sms(4500, "13:20", "900000000016")], [(4500, D)], ["qr"]),
    ("ఇంటి నుంచి పని ఉద్యోగం అని చెప్పి ఉదయం 10:30కి ₹3,000 కట్టించుకున్నారు. ఉదయం 11:15కి ఇంకో ₹7,000 కట్టాను.",
     [sms(3000, "10:30", "900000000017")], [(3000, M), (7000, S)], ["job"]),
    ("ట్రేడింగ్ యాప్‌లో లాభాలు వస్తాయని చెప్పారు. ఉదయం 9:45కి ఇరవై ఐదు వేలు పంపాను.",
     [sms(25000, "09:45", "900000000018"), sms(10000, "09:52", "900000000019")],
     [(25000, M), (10000, N)], ["investment"]),
    ("నా OTP అడిగారు, చెప్పాను. మధ్యాహ్నం 12:40కి ₹18,000 పోయాయి.",
     [sms(18000, "12:40", "900000000020")], [(18000, M)], ["otp", "other"]),
    ("बैंक से बोल रहा हूँ कहकर KYC के लिए फ़ोन आया। दोपहर 2:20 बजे मेरे ₹22,000 कट गए।",
     [sms(22000, "14:20", "900000000021")], [(22000, M)], ["kyc"]),
    ("मैं फ्रिज बेच रहा था। खरीदार ने QR कोड भेजा और दोपहर 1:15 बजे आठ हज़ार रुपये चले गए।",
     [sms(8500, "13:15", "900000000022")], [(8500, D)], ["qr"]),
    ("घर बैठे काम के नाम पर सुबह 10 बजे ₹1,500 लिए, फिर सुबह 10:50 बजे ₹4,000 और लिए।",
     [sms(1500, "10:00", "900000000023"), sms(4000, "10:50", "900000000024")],
     [(1500, M), (4000, M)], ["job"]),
    ("निवेश पर दोगुना पैसा देने का वादा किया। सुबह 11:30 बजे पच्चीस हज़ार रुपये भेजे।",
     [], [(25000, S)], ["investment"]),
    ("मैंने फ़ोन पर OTP बता दिया और दोपहर 12:10 बजे ₹6,700 कट गए।",
     [sms(6700, "12:10", "900000000025"), sms(3300, "12:12", "900000000026", "Sample Wallet")],
     [(6700, M), (3300, N)], ["otp", "other"]),
]


def check(story, messages, expected, scams):
    """Run one case and compare it with the hand-written answer."""
    read = read_story(story, NOW)
    evidence = read_sms("\n".join(messages), NOW) if messages else []
    found = cross_check(read["payments"], evidence, read["stated_total"])
    got = sorted((p["amount"] or 0, p["status"]) for p in found)
    given_ids = {m.split("UPI Ref ")[1][:12] for m in messages if "UPI Ref " in m}
    got_ids = {p["txn_id"] for p in found if p["txn_id"]}
    return {
        "payments_correct": got == sorted(expected),
        "ids_correct": got_ids == given_ids,
        "scam_type_correct": read["scam_type"] in scams,
        "expected": sorted(expected),
        "got": got,
        "scam_type": read["scam_type"],
    }


def main():
    service = sys.argv[1] if len(sys.argv) > 1 else "gemini"
    # Test one service at a time, without the backup
    ask = {"groq": helpers.ask_groq_json, "gemini": helpers.ask_gemini_text_json}[service]
    last = [0.0]

    def paced(prompt, system):
        # Free plans limit requests and tokens per minute, so start one every 7 seconds
        time.sleep(max(0, last[0] + 7 - time.time()))
        last[0] = time.time()
        for _ in range(4):
            try:
                return ask(prompt, system)
            except Exception as e:
                # Wait only as long as the service asks; a long wait means a daily limit
                asked = re.search(r"retryDelay\D+(\d+)|try again in (\d+)(?:\.\d+)?s", str(e))
                delay = int(asked[1] or asked[2]) + 1 if asked else None
                if delay is None and re.match(r"50[0-9]\b", str(e)):
                    delay = 20  # the service is overloaded for a moment
                if delay is None or delay > 70:
                    raise
                quota = re.search(r"quotaId\W+(\w+)", str(e))
                print(f"  {quota[1] if quota else 'busy'}: waiting {delay}s", flush=True)
                time.sleep(delay)
        raise RuntimeError("still busy or limited after four tries")

    fraud.ask_text_json = paced
    rows = []
    for number, case in enumerate(CASES, 1):
        try:
            row = check(*case)
        except Exception as e:
            sys.exit(f"Stopped at case {number}, nothing saved: {str(e)[:1500]}")
        row = {"case": number, **row}
        rows.append(row)
        ok = row["payments_correct"] and row["ids_correct"] and row["scam_type_correct"]
        print(number, "ok" if ok else f"CHECK {row}", flush=True)
    summary = {
        "service": service,
        "cases": len(rows),
        **{k: sum(r[k] for r in rows) for k in ("payments_correct", "ids_correct", "scam_type_correct")},
    }
    print(summary)
    with open(f"eval_results_{service}.json", "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "rows": rows}, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
