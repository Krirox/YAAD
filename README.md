# Yaad

A phone call that searches unclaimed family money from a spoken memory.

Rs 73,241 crore already belongs to Indian families. In March 2026, the Finance Ministry told Parliament the three piles: bank deposits Rs 60,518 crore (31 January 2026), insurance Rs 8,973.89 crore (28 February 2026), and mutual funds Rs 3,749.34 crore (the same day). A national drive, Your Money, Your Right, had already returned Rs 5,777 crore to people who could fill a form.

The daughter in the demo cannot. She knows her father, the village, that an agent used to come to the house, and that the amount was “do lakh.” UDGAM, Bima Bharosa, and SEBI’s MITRA ask for a bank, a policy number, a PAN, or a folio. IRDAI’s own unclaimed-assets booklet says that if the policy number is not known, visit the insurer’s office.

Yaad takes the sentence she can say.

## What this build does

One screen. She types the memory, or records it, or uploads a clip. The practice index has 50 invented records, including three that a careless listener would mix up:

| Record | Why it is tempting |
|---|---|
| Ram Singh, Khairthal, life insurance, Rs 2,00,000 | The one the sentence describes |
| Ram Singh, Alwar, bank deposit, Rs 20,000 | Same name. Dropping “lakh” lands here |
| Sita Ram, Khairthal, mutual fund, Rs 2,00,000 | Same village, same amount, a close name |

On the sample sentence the life policy stays, and the other two are shown and not chosen. If she says only “Ram Singh, Khairthal, two lakh,” two records are close and Yaad asks one question instead of guessing. An unknown family is refused.

The spoken answer names the amount, the three papers, and helpline 1 5 5 2 5 5. It says the search is on a practice list. It does not ask for money, an OTP, or a transfer.

## How the models are used

- **Prisma v2.5** listens. REST `POST /stt/v3` with `format=transcribe`, so inverse text normalization can write “do lakh” as a rupee figure. This runs only when `GNANI_API_KEY` is set.
- **The local ranker** searches the 50 records. It is not Evon. The screen says `local`. Evon v3.3 is open weights, not on the student API. `yaad/evon.py` raises until those weights are actually loaded.
- **Timbre v2.5** speaks the answer. Hindi uses Nalini, Hinglish uses Poorvi, Tamil uses Trisha. This also waits for the key.

A typed memory works with no key. That is the path to use while the key is still empty.

## Run it

From this folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m unittest discover -s tests
.\.venv\Scripts\python -m yaad.score
.\.venv\Scripts\python -m yaad.rehearse
.\.venv\Scripts\python -m uvicorn yaad.app:app --port 8000
```

Open http://127.0.0.1:8000 . Press “Use the sample sentence”, then “Search this memory”.

Copy `.env.example` to `.env` and set `GNANI_API_KEY` from https://app.gnani.ai/voice when you have the 5,000 contest credits. Do not commit that file. `yaad.rehearse` speaks the twenty memories in Poorvi and listens with Prisma. `yaad.acted` speaks them in Yashvi. Both reuse wavs and transcripts already on disk.

## Scores on the twenty memories

Written sentences:

- Right record first: 12 / 12
- Amount exact: 19 / 19 (the one memory with no amount is the refusal “ask the time”)
- One question kept: 3 / 3
- Correct refusal: 5 / 5

Timbre spoke the same twenty lines and Prisma listened. Hinglish comes back in Devanagari, and the ranker spells it back to Latin before it scores. This is a rehearsal, not a person on a phone.

- Clean: right record 12 / 12, amount 19 / 19, refusal 5 / 5
- Noisy 8 kHz, about 15 dB under the speech: right record 10 / 12, amount 17 / 19, refusal 5 / 5

The two noisy record misses are names Prisma did not recover: Ganpat Rao came back as जानपतरा, and Tularam Verma came back as सुलरम. Murugan’s amount was heard as 8,00,000, and the record still matched. The line-by-line notes are in `audio/rehearsal/SCORES.txt`.

The same twenty lines were then spoken by Timbre’s Yashvi, a conversational caller, at speed 0.86. That audio is synthetic. It is not a microphone recording. Files are in `audio/acted/`.

- Clean: right record 12 / 12, amount 17 / 19, refusal 5 / 5
- Noisy 8 kHz: right record 11 / 12, amount 10 / 19, refusal 5 / 5

On that noisy line Ganpat Rao came back as गणपत राव and the record matched. Tularam Verma came back as तुलाराम वर्मा, with Rs 5,00,000, and the record matched. The one noisy record miss is the long Khairthal sentence: the village came back as हेड and “do lakh” as दूल्हा. Clear new spellings of the same names are folded. जानपतरा is not. Notes are in `audio/acted/SCORES.txt`.

## The 60-second film

`film/yaad-60.mp4` is 1920×1080 and runs 60.00 seconds. It shows the empty policy-number form, the sentence, the Alwar Rs 20,000 card and the Sita Ram card going grey while the Khairthal life policy stays, then Timbre’s Hindi answer, then the practice-index banner with `#GnaniAI` and `#GreatIndianAIInternshipChallenge`. The picture is drawn from the same search the screen uses. The sound is `audio/hindi-answer.wav`, with no music added. `python -m yaad.film` cuts it again. The times are in `film/CUT.txt`.

## Contest facts that bind the build

One entry. Solo or two people. Deadline 11:59 PM IST, 10 November 2026. Synthetic audio only: no real phone numbers, account numbers, Aadhaar, PAN, or anyone’s real calls. Post the 60-second film before the email submission, tag Gnani, and keep the post live. Hashtags: `#GnaniAI` and `#GreatIndianAIInternshipChallenge`.

The internship and the cash award are different. The shortlist follows real attention on that post, then a check that the entry uses Gnani, then an interview. The stipend is per person. A team can take only one cash award. Write this entry for the Real Deal.

The steps, and what is already done, are in `TODO.md`.
