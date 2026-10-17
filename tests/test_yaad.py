import unittest

from yaad.amounts import format_inr, parse_amount
from yaad.letters import to_latin
from yaad.answer import speakable
from yaad.clips import CLIPS
from yaad.evon import EvonNotReady, search_with_evon
from yaad.film import card_row, timeline
import array
import io
import wave

from yaad.gnani import fix_wav_sizes
from yaad.phone import to_phone
from fastapi.testclient import TestClient

from yaad.app import app
from yaad.score import evaluate, evaluate_heard
from yaad.records import RECORDS
from yaad.search import search_memory

SAMPLE = (
    "My father, Ram Singh, village Khairthal. An agent used to come to the house, "
    "before Dussehra. I think it was do lakh. I don't know the company."
)


class AmountTests(unittest.TestCase):
    def test_spoken_and_itn_figures(self):
        self.assertEqual(parse_amount("I think it was do lakh"), 200000)
        self.assertEqual(parse_amount("around two lakh"), 200000)
        self.assertEqual(parse_amount("bees hazaar"), 20000)
        self.assertEqual(parse_amount("dedh lakh"), 150000)
        self.assertEqual(parse_amount("sawa ek lakh"), 125000)
        self.assertEqual(parse_amount("paune do lakh"), 175000)
        self.assertEqual(parse_amount("The card says Rs 2,00,000"), 200000)
        self.assertEqual(parse_amount("₹2,00,000"), 200000)
        self.assertIsNone(parse_amount("I am only calling to ask the time"))

    def test_indian_grouping(self):
        self.assertEqual(format_inr(200000), "2,00,000")
        self.assertEqual(format_inr(20000), "20,000")

    def test_prisma_digits_and_devanagari_words(self):
        self.assertEqual(parse_amount("आई थिंक इट वॉज़ 2,00,000"), 200000)
        self.assertEqual(parse_amount("2 lakh"), 200000)
        self.assertEqual(parse_amount("20 hazaar"), 20000)
        self.assertEqual(parse_amount("5 लाख"), 500000)
        self.assertEqual(parse_amount("सवा इखलाक"), 125000)
        self.assertEqual(parse_amount("सवा एक लाख"), 125000)
        self.assertEqual(parse_amount("सवा 1,00,000"), 125000)
        self.assertEqual(parse_amount("गणपत राओ, नाशिक, अबाउट 1,00,000"), 100000)
        self.assertEqual(parse_amount("डेढ़ लाख"), 150000)
        self.assertEqual(to_latin(SAMPLE), SAMPLE)


class IndexTests(unittest.TestCase):
    def test_fifty_invented_records(self):
        self.assertEqual(len(RECORDS), 50)
        self.assertEqual(len({row["id"] for row in RECORDS}), 50)
        ids = {row["id"] for row in RECORDS}
        self.assertIn("life-ram-singh-khairthal", ids)
        self.assertIn("bank-ram-singh-alwar", ids)
        self.assertIn("mf-sita-ram-khairthal", ids)
        for row in RECORDS:
            self.assertNotIn("pan", row)
            self.assertNotIn("phone", row)


class SearchTests(unittest.TestCase):
    def test_the_film_picks_the_life_policy_and_shows_both_lookalikes(self):
        found = search_memory(SAMPLE)
        self.assertEqual(found["status"], "match")
        self.assertEqual(found["winner_id"], "life-ram-singh-khairthal")
        self.assertEqual(found["spoken_amount_inr"], 200000)
        self.assertEqual(found["engine"], "local")
        shown = [row["id"] for row in found["shown"]]
        self.assertEqual(shown[0], "life-ram-singh-khairthal")
        self.assertIn("bank-ram-singh-alwar", shown)
        self.assertIn("mf-sita-ram-khairthal", shown)

    def test_a_vague_memory_asks_one_question(self):
        found = search_memory("Ram Singh, village Khairthal, around two lakh. I do not know the company.")
        self.assertEqual(found["status"], "question")
        self.assertIsNone(found["winner_id"])
        self.assertIn("agent", found["question"].lower())

    def test_an_unknown_family_is_refused(self):
        found = search_memory("Farooq Sheikh in Barmer said teen hazaar.")
        self.assertEqual(found["status"], "refuse")
        self.assertEqual(found["shown"], [])

    def test_prisma_devanagari_still_finds_him(self):
        heard = (
            "माय फादर राम सिंह विलेज खारथल एन एजेंट यूज़्ड टू कम टू दी हाउस "
            "बिफोर दशहरा आई थिंक इट वॉज़ 2,00,000 आई डोन्ट नो दी कंपनी"
        )
        found = search_memory(heard)
        self.assertEqual(found["status"], "match")
        self.assertEqual(found["winner_id"], "life-ram-singh-khairthal")
        self.assertEqual(found["spoken_amount_inr"], 200000)
        vague = "माय फादर राम सिंह विलेज खैरथल अराउंड 2,00,000 आई डू नॉट नो दी कंपनी"
        asked = search_memory(vague)
        self.assertEqual(asked["status"], "question")
        self.assertIsNone(asked["winner_id"])
        self.assertEqual(search_memory("गणपत राओ, नाशिक, दी एजेंट सैड अबाउट 1,00,000")["winner_id"], "life-insurance-ganpat-rao-nashik")
        self.assertEqual(search_memory("तुलाराम वर्मा ऑफ़ बिलासपुर एन एजेंट 5,00,000")["winner_id"], "life-insurance-tularam-verma-bilaspur")
        self.assertEqual(search_memory("पद्मा हिगदे इन मैसूर दी एजेंट सैड डेढ़ लाख")["winner_id"], "life-insurance-padma-hegde-mysuru")
        self.assertEqual(search_memory("निर्मला जोशी प्रयाग एन एजेंट डू लाख")["winner_id"], "life-insurance-nirmala-joshi-prayagraj")
        self.assertEqual(search_memory("जानपतरा नाशिक दी एजेंट सैड अबाउट एकलाक")["status"], "refuse")
        refused = search_memory("आई एम ओनली कॉलिंग टू आस्क दी टाइम")
        self.assertEqual(refused["status"], "refuse")
        self.assertEqual(refused["shown"], [])

    def test_itn_figure_still_finds_him(self):
        found = search_memory("Ram Singh, Khairthal, an agent came before Dussehra. Amount ₹2,00,000.")
        self.assertEqual(found["winner_id"], "life-ram-singh-khairthal")


class AnswerTests(unittest.TestCase):
    def test_the_spoken_answer_names_the_money_and_stops(self):
        speech = speakable(search_memory(SAMPLE), "hi-en")
        self.assertIn("Rs 2,00,000", speech)
        self.assertIn("practice list", speech)
        self.assertIn("1 5 5 2 5 5", speech)
        self.assertIn("I will not ask you for money", speech)
        self.assertNotIn("OTP is", speech)

    def test_hindi_and_tamil_also_refuse_to_collect(self):
        found = search_memory(SAMPLE)
        for language in ("hi-IN", "ta-IN"):
            speech = speakable(found, language)
            self.assertIn("1 5 5 2 5 5", speech)
            self.assertIn("OTP", speech)


class ScoreTests(unittest.TestCase):
    def test_a_transcript_is_scored_the_same_way_as_the_sentence(self):
        same = evaluate_heard(CLIPS, [clip["text"] for clip in CLIPS])
        text = evaluate()
        self.assertEqual(same["right_record_first"], text["right_record_first"])
        self.assertEqual(same["amount_exact"], text["amount_exact"])
        self.assertEqual(same["correct_refusal"], text["correct_refusal"])

    def test_a_wrong_transcript_misses_the_record(self):
        report = evaluate_heard([CLIPS[0]], ["I am only calling to ask the time."])
        self.assertEqual(report["right_record_first"], {"hit": 0, "of": 1})
        self.assertEqual(report["amount_exact"], {"hit": 0, "of": 1})

    def test_twenty_scripted_memories(self):
        self.assertEqual(len(CLIPS), 20)
        report = evaluate()
        self.assertEqual(report["right_record_first"], {"hit": 12, "of": 12})
        self.assertEqual(report["one_question"], {"hit": 3, "of": 3})
        self.assertEqual(report["correct_refusal"], {"hit": 5, "of": 5})
        self.assertEqual(report["amount_exact"]["hit"], report["amount_exact"]["of"])


class ScreenTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health_does_not_pretend_evon_is_loaded(self):
        health = self.client.get("/api/health").json()
        self.assertEqual(health["records"], 50)
        self.assertEqual(health["search"], "local")
        self.assertEqual(health["evon"], "not-loaded")
        self.assertIn(health["prisma"], ("ready", "missing-key"))
        self.assertEqual(health["prisma"], health["timbre"])

    def test_the_page_says_this_is_not_a_payment(self):
        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        self.assertIn("Practice index", page.text)
        self.assertIn("does not collect money", page.text)
        script = self.client.get("/static/yaad.js")
        self.assertEqual(script.status_code, 200)
        self.assertIn("not chosen", script.text)

    def test_an_empty_memory_is_refused_before_any_search(self):
        empty = self.client.post("/api/search", json={"transcript": "   "})
        self.assertEqual(empty.status_code, 400)
        self.assertIn("remember", empty.json()["detail"].lower())
        silent = self.client.post("/api/speak", json={"text": "  "})
        self.assertEqual(silent.status_code, 400)
        blank = self.client.post("/api/listen", files={"audio_file": ("memory.wav", b"", "audio/wav")})
        self.assertEqual(blank.status_code, 400)

    def test_the_sample_stays_local_and_leaves_the_lookalikes_unchosen(self):
        body = self.client.post("/api/search", json={"transcript": SAMPLE, "language": "hi-en"}).json()
        self.assertEqual(body["engine"], "local")
        self.assertEqual(body["status"], "match")
        self.assertEqual(body["winner_id"], "life-ram-singh-khairthal")
        self.assertIn("1 5 5 2 5 5", body["speech"])
        self.assertIn("practice list", body["speech"])
        self.assertIn("does not collect money", body["banner"])
        flags = {row["id"]: row["winner"] for row in body["shown"]}
        self.assertTrue(flags["life-ram-singh-khairthal"])
        self.assertFalse(flags["bank-ram-singh-alwar"])
        self.assertFalse(flags["mf-sita-ram-khairthal"])

    def test_a_thin_memory_asks_and_an_unknown_one_refuses(self):
        asked = self.client.post(
            "/api/search",
            json={"transcript": "Ram Singh, village Khairthal, around two lakh. I do not know the company."},
        ).json()
        self.assertEqual(asked["status"], "question")
        self.assertIsNone(asked["winner_id"])
        self.assertTrue(asked["question"])
        self.assertTrue(all(row["winner"] is False for row in asked["shown"]))
        refused = self.client.post(
            "/api/search",
            json={"transcript": "Farooq Sheikh in Barmer said teen hazaar."},
        ).json()
        self.assertEqual(refused["status"], "refuse")
        self.assertEqual(refused["shown"], [])
        self.assertIn("1 5 5 2 5 5", refused["speech"])


class PhoneTests(unittest.TestCase):
    def _tone(self) -> bytes:
        samples = array.array("h", [int(8000 * (1 if (i // 20) % 2 == 0 else -1)) for i in range(24000)])
        buf = io.BytesIO()
        with wave.open(buf, "wb") as dst:
            dst.setnchannels(1)
            dst.setsampwidth(2)
            dst.setframerate(24000)
            dst.writeframes(samples.tobytes())
        return buf.getvalue()

    def test_phone_line_is_eight_kilohertz_and_repeatable(self):
        tone = self._tone()
        first = to_phone(tone, seed=3)
        second = to_phone(tone, seed=3)
        other = to_phone(tone, seed=4)
        self.assertEqual(first, second)
        self.assertNotEqual(first, other)
        with wave.open(io.BytesIO(first), "rb") as heard:
            self.assertEqual(heard.getframerate(), 8000)
            self.assertEqual(heard.getnchannels(), 1)
            self.assertAlmostEqual(heard.getnframes() / 8000, 1.0, delta=0.05)


class WavTests(unittest.TestCase):
    def test_timbre_placeholder_sizes_become_the_real_length(self):
        payload = b"\x00\x01" * 100
        raw = (
            b"RIFF"
            + b"\xff\xff\xff\xff"
            + b"WAVE"
            + b"fmt "
            + (16).to_bytes(4, "little")
            + (1).to_bytes(2, "little")
            + (1).to_bytes(2, "little")
            + (24000).to_bytes(4, "little")
            + (48000).to_bytes(4, "little")
            + (2).to_bytes(2, "little")
            + (16).to_bytes(2, "little")
            + b"data"
            + b"\xff\xff\xff\xff"
            + payload
        )
        fixed = fix_wav_sizes(raw)
        self.assertEqual(int.from_bytes(fixed[4:8], "little"), len(fixed) - 8)
        self.assertEqual(int.from_bytes(fixed[40:44], "little"), len(payload))


class FilmTests(unittest.TestCase):
    def test_the_cut_is_sixty_seconds_and_greys_the_two_lookalikes(self):
        marks = timeline(28.09)
        self.assertEqual(marks["duration"], 60.0)
        self.assertLess(marks["form_end"], marks["sentence_end"])
        self.assertLess(marks["sentence_end"], marks["speech_start"])
        self.assertAlmostEqual(marks["banner_start"], marks["speech_start"] + 28.09, places=2)
        self.assertAlmostEqual(marks["banner_start"] + marks["banner"], 60.0, places=2)
        found = search_memory(SAMPLE)
        row = card_row(found["shown"], found["winner_id"])
        self.assertEqual(row[0]["amount_inr"], 20000)
        self.assertEqual(row[0]["place"], "Alwar")
        self.assertEqual(row[1]["id"], "life-ram-singh-khairthal")
        self.assertEqual(row[2]["person"], "Sita Ram")
        self.assertEqual(row[2]["amount_inr"], 200000)


class EvonTests(unittest.TestCase):
    def test_weights_are_not_pretended(self):
        with self.assertRaises(EvonNotReady):
            search_with_evon("Ram Singh")


if __name__ == "__main__":
    unittest.main()
