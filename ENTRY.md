# Yaad — the post and the Real Deal entry

Nothing here has been published. Post the film first, on LinkedIn or X, tag Gnani, and keep the post live. Then nominate that link in the submission form that arrived by email. Deadline: 11:59 PM IST, 10 November 2026.

The film file is `film/yaad-60.mp4`. The code repo is private: https://github.com/Krirox/YAAD

## LinkedIn

Tag the company page: https://www.linkedin.com/company/gnani-ai

Attach `film/yaad-60.mp4`.

Yaad is a phone call that searches unclaimed family money from a spoken memory.

In March 2026 the Finance Ministry told Parliament that Rs 73,241 crore already belongs to Indian families: bank deposits, insurance, and mutual funds. The official doors ask for a bank, a policy number, a PAN, or a folio. The daughter in this demo does not have them. She knows her father, the village, that an agent used to come to the house, and that the amount was “do lakh.”

Yaad keeps the Khairthal life policy of Rs 2,00,000. It shows the two easy mistakes and does not choose them: Ram Singh of Alwar, Rs 20,000, and Sita Ram of Khairthal, Rs 2,00,000. If the memory is too thin, it asks one question. If nothing fits, it refuses. It names the papers, it gives the public helpline 155255, and it does not ask for money, an OTP, or a transfer.

The listening is Prisma v2.5. The answer is Timbre v2.5, in Hindi and in Tamil. The ranker on this laptop is local. Evon v3.3 is Apache-2.0 and public, and it needs an H100, an H200, or an A100. This machine has an 8 GB laptop GPU, so the screen says local and does not pretend.

The records are invented. There are no real phone numbers, account numbers, Aadhaar numbers, PANs, or anyone’s real calls.

#GnaniAI #GreatIndianAIInternshipChallenge

## X

Tag @GnaniAi. Attach the same film.

Yaad searches unclaimed family money from the sentence a daughter can actually say. Prisma listens. Timbre answers in Hindi and Tamil, names the papers, and does not ask for money. The Rs 20,000 lookalike and Sita Ram go grey. The Khairthal life policy stays.

#GnaniAI #GreatIndianAIInternshipChallenge

## Written entry, aimed at the Real Deal

Title: Yaad

The problem. Rs 73,241 crore of unclaimed money already belongs to Indian families. In the figures the Finance Ministry gave Parliament, bank deposits were Rs 60,518 crore on 31 January 2026, insurance was Rs 8,973.89 crore on 28 February 2026, and mutual funds were Rs 3,749.34 crore the same day. A national drive, Your Money, Your Right, had already returned Rs 5,777 crore to people who could fill a form.

The person this is for cannot fill that form. She is the daughter of a man who died, or a relative in a village, and the only things she can say are a name, a place, that an agent used to come to the house, and a spoken amount such as “do lakh.” UDGAM asks for a bank. Bima Bharosa asks for a policy number. SEBI’s MITRA asks for a PAN or a folio. IRDAI’s own unclaimed-assets booklet says that if the policy number is not known, visit the insurer’s office. That is the door she cannot open.

What Yaad does. One screen. She types the memory, or records it, or uploads a clip. A practice index of 50 invented records answers. On the sample sentence the life policy of Ram Singh, Khairthal, Rs 2,00,000 stays chosen. Ram Singh of Alwar, a bank deposit of Rs 20,000, and Sita Ram of Khairthal, a mutual fund of Rs 2,00,000, are shown and not chosen. A vague memory gets one question. An unrelated call is refused. The spoken answer names the three papers the payer will ask for, says this is a search on a practice list and not a payment, gives the public helpline 1 5 5 2 5 5, and does not ask for money, an OTP, or a transfer.

Gnani technology used. Prisma v2.5 transcribes the clip with inverse text normalization, so “do lakh” can come back as a rupee figure. Timbre v2.5 speaks the answer. Hindi and Tamil files are in the repo, and Prisma read the Hindi file back as the practice-list answer, including Rs 2,00,000. Evon v3.3 is not in the running path. The weights are Apache-2.0 at https://huggingface.co/gnani/gnani-evon-v3.3-30B-A3B and the model card requires an H100 80GB, an H200, or an A100. Checked on 17 October 2026, this laptop has an NVIDIA GeForce RTX 5070 with 8151 MiB. The ranker is local, and the screen says so.

Scores on twenty scripted memories. Written sentences: right record 12/12, amount exact 19/19, correct refusal 5/5. Timbre spoke them and Prisma listened. Clean: 12/12, 19/19, 5/5. Noisy 8 kHz: 10/12, 17/19, 5/5. A second caller voice, Timbre’s Yashvi, was scored the same way. Clean: 12/12, 17/19, 5/5. Noisy: 11/12, 10/19, 5/5. The two names the first noisy pass lost, Ganpat Rao and Tularam Verma, were recovered. The slower caller lost more amount words. Those numbers are the claim. They are not a promise about a real family’s money.

Why this is the Real Deal. The user is not a company buying a call centre. She is a person who has a memory and does not have a form. The build refuses to guess, refuses to collect money, and keeps the tempting wrong records visible so a listener can see what was not chosen.

What is still true. The index is practice data. Nothing here is a payment, a claim, or a substitute for UDGAM, Bima Bharosa, or MITRA.
