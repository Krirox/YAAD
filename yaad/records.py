"""Fifty invented unclaimed records. None of these people, amounts, or files are real."""

from __future__ import annotations

# person, place, state, kind, amount_inr, year, clues, relation
_SPECIALS = [
    {
        "id": "life-ram-singh-khairthal",
        "person": "Ram Singh",
        "aliases": ["Raam Singh"],
        "place": "Khairthal",
        "state": "Rajasthan",
        "kind": "life_insurance",
        "amount_inr": 200000,
        "year": 2009,
        "clues": ["agent", "dussehra", "house"],
        "relation": "father",
    },
    {
        "id": "bank-ram-singh-alwar",
        "person": "Ram Singh",
        "aliases": ["Raam Singh"],
        "place": "Alwar",
        "state": "Rajasthan",
        "kind": "bank_deposit",
        "amount_inr": 20000,
        "year": 2013,
        "clues": ["passbook"],
        "relation": "father",
    },
    {
        "id": "mf-sita-ram-khairthal",
        "person": "Sita Ram",
        "aliases": ["Sitaram"],
        "place": "Khairthal",
        "state": "Rajasthan",
        "kind": "mutual_fund",
        "amount_inr": 200000,
        "year": 2015,
        "clues": ["folio"],
        "relation": "uncle",
    },
    {
        "id": "bank-ram-singh-khairthal",
        "person": "Ram Singh",
        "aliases": ["Raam Singh"],
        "place": "Khairthal",
        "state": "Rajasthan",
        "kind": "bank_deposit",
        "amount_inr": 190000,
        "year": 2010,
        "clues": ["branch"],
        "relation": "father",
    },
]

# The rest are distractors. Names and places stay unique against the four specials.
_FILLERS = [
    ("Kamla Devi", "Sitapur", "Uttar Pradesh", "life_insurance", 75000, 2004, ["agent"], "mother"),
    ("Hussain Ali", "Lucknow", "Uttar Pradesh", "bank_deposit", 125000, 2011, ["passbook"], "father"),
    ("Geeta Bai", "Kanpur", "Uttar Pradesh", "mutual_fund", 80000, 2016, ["folio"], "mother"),
    ("Prakash Yadav", "Patna", "Bihar", "life_insurance", 300000, 2001, ["agent"], "father"),
    ("Savita Kumari", "Gaya", "Bihar", "bank_deposit", 45000, 2014, ["branch"], "spouse"),
    ("Ramesh Mahato", "Muzaffarpur", "Bihar", "life_insurance", 150000, 2008, ["agent"], "father"),
    ("Anita Toppo", "Ranchi", "Jharkhand", "mutual_fund", 60000, 2018, ["sip"], "sister"),
    ("Budhni Devi", "Dhanbad", "Jharkhand", "life_insurance", 100000, 2006, ["agent"], "mother"),
    ("Suresh Patel", "Ahmedabad", "Gujarat", "bank_deposit", 250000, 2012, ["fd"], "father"),
    ("Kiran Ben", "Surat", "Gujarat", "life_insurance", 180000, 2003, ["agent"], "mother"),
    ("Mahesh Desai", "Rajkot", "Gujarat", "mutual_fund", 90000, 2017, ["folio"], "brother"),
    ("Laxmi Bai", "Indore", "Madhya Pradesh", "life_insurance", 50000, 1999, ["agent"], "mother"),
    ("Raju More", "Bhopal", "Madhya Pradesh", "bank_deposit", 70000, 2015, ["passbook"], "father"),
    ("Sunita Pawar", "Pune", "Maharashtra", "mutual_fund", 220000, 2019, ["sip"], "spouse"),
    ("Ganpat Rao", "Nashik", "Maharashtra", "life_insurance", 110000, 2005, ["agent"], "father"),
    ("Shobha Kulkarni", "Kolhapur", "Maharashtra", "bank_deposit", 35000, 2011, ["branch"], "mother"),
    ("Imran Shaikh", "Solapur", "Maharashtra", "life_insurance", 160000, 2007, ["dussehra"], "father"),
    ("Mary D'Souza", "Nagpur", "Maharashtra", "mutual_fund", 55000, 2014, ["folio"], "sister"),
    ("Thomas Kutty", "Kochi", "Kerala", "bank_deposit", 140000, 2010, ["fd"], "father"),
    ("Leela Amma", "Thrissur", "Kerala", "life_insurance", 85000, 2002, ["agent"], "mother"),
    ("Murugan Pillai", "Madurai", "Tamil Nadu", "life_insurance", 95000, 2006, ["agent"], "father"),
    ("Lakshmi Ammal", "Coimbatore", "Tamil Nadu", "bank_deposit", 210000, 2013, ["passbook"], "mother"),
    ("Selvam Nadar", "Tirunelveli", "Tamil Nadu", "mutual_fund", 40000, 2018, ["sip"], "brother"),
    ("Kannagi Raman", "Thanjavur", "Tamil Nadu", "life_insurance", 130000, 2004, ["agent"], "mother"),
    ("Arumugam Thevar", "Salem", "Tamil Nadu", "bank_deposit", 28000, 2009, ["branch"], "father"),
    ("Padma Hegde", "Mysuru", "Karnataka", "life_insurance", 175000, 2008, ["agent"], "mother"),
    ("Basappa Gowda", "Hubballi", "Karnataka", "bank_deposit", 64000, 2012, ["fd"], "father"),
    ("Yellamma Bai", "Ballari", "Karnataka", "mutual_fund", 48000, 2016, ["folio"], "mother"),
    ("Narasimha Rao", "Warangal", "Telangana", "life_insurance", 240000, 2000, ["agent"], "father"),
    ("Sujatha Reddy", "Vijayawada", "Andhra Pradesh", "bank_deposit", 99000, 2015, ["passbook"], "spouse"),
    ("Appala Naidu", "Visakhapatnam", "Andhra Pradesh", "life_insurance", 70000, 2005, ["agent"], "father"),
    ("Venkatesh Babu", "Kurnool", "Andhra Pradesh", "mutual_fund", 150000, 2017, ["sip"], "brother"),
    ("Satyabhama", "Guntur", "Andhra Pradesh", "life_insurance", 55000, 2003, ["agent"], "mother"),
    ("Bijay Swain", "Cuttack", "Odisha", "bank_deposit", 82000, 2011, ["branch"], "father"),
    ("Pramila Das", "Berhampur", "Odisha", "life_insurance", 120000, 2007, ["agent"], "mother"),
    ("Dorjee Lama", "Siliguri", "West Bengal", "mutual_fund", 30000, 2019, ["folio"], "brother"),
    ("Anjali Barman", "Guwahati", "Assam", "life_insurance", 65000, 2010, ["agent"], "mother"),
    ("Harpreet Kaur", "Amritsar", "Punjab", "bank_deposit", 310000, 2008, ["fd"], "mother"),
    ("Jaswant Singh", "Ludhiana", "Punjab", "life_insurance", 145000, 2002, ["agent"], "father"),
    ("Meena Sahu", "Raipur", "Chhattisgarh", "mutual_fund", 72000, 2016, ["sip"], "spouse"),
    ("Tularam Verma", "Bilaspur", "Chhattisgarh", "life_insurance", 500000, 1998, ["agent"], "father"),
    ("Fatima Bano", "Jodhpur", "Rajasthan", "bank_deposit", 41000, 2014, ["passbook"], "mother"),
    ("Heera Lal", "Udaipur", "Rajasthan", "life_insurance", 88000, 2006, ["dussehra"], "father"),
    ("Shanti Devi", "Agra", "Uttar Pradesh", "mutual_fund", 110000, 2013, ["folio"], "mother"),
    ("Om Prakash", "Varanasi", "Uttar Pradesh", "bank_deposit", 260000, 2009, ["branch"], "father"),
    ("Nirmala Joshi", "Prayagraj", "Uttar Pradesh", "life_insurance", 195000, 2001, ["agent"], "mother"),
]


def _slug(person: str, place: str, kind: str) -> str:
    raw = f"{kind}-{person}-{place}".lower().replace("'", "")
    out = []
    prev_dash = False
    for ch in raw:
        if ch.isascii() and ch.isalnum():
            out.append(ch)
            prev_dash = False
        elif not prev_dash:
            out.append("-")
            prev_dash = True
    return "".join(out).strip("-")


def load_records() -> list[dict]:
    records = [dict(row) for row in _SPECIALS]
    for person, place, state, kind, amount, year, clues, relation in _FILLERS:
        records.append(
            {
                "id": _slug(person, place, kind),
                "person": person,
                "aliases": [],
                "place": place,
                "state": state,
                "kind": kind,
                "amount_inr": amount,
                "year": year,
                "clues": list(clues),
                "relation": relation,
            }
        )
    return records


RECORDS = load_records()
