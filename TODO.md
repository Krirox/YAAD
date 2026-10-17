# Yaad — build steps

Mark a step done only after it has been run, not when it is planned.

## Done

- [x] Write the README, the rules that bind the build, and this list.
- [x] Put 50 invented records in the practice index, including Ram Singh of Khairthal (Rs 2,00,000, life), Ram Singh of Alwar (Rs 20,000, bank), and Sita Ram of Khairthal (Rs 2,00,000, mutual fund).
- [x] Parse spoken amounts and ITN figures. “do lakh” and “Rs 2,00,000” both become 200000.
- [x] Rank a memory into a match, one question, or a refusal. The ranker is local and is not called Evon.
- [x] On the sample sentence, keep the life policy and show both lookalikes.
- [x] Write the spoken answer in Hinglish, Hindi, and Tamil. It names the papers and 1 5 5 2 5 5, and it does not ask for money.
- [x] Add Prisma (`format=transcribe`) and Timbre clients. They stay disconnected until `GNANI_API_KEY` is set.
- [x] Serve one screen at http://127.0.0.1:8000 with the practice-index banner. Checked in the browser: the sample sentence keeps the Khairthal life policy and shows the Alwar and Sita Ram cards unchosen; a vague memory asks one question; an unrelated call is refused; Hindi and Tamil answers include 1 5 5 2 5 5. Timbre answers with the missing-key message until the key is set.
- [x] Score 20 scripted memories: right record 12/12, amount exact 19/19, correct refusal 5/5.
- [x] Put `GNANI_API_KEY` in `.env`. The example file stays blank. Health reports Prisma and Timbre ready.
- [x] Hear the answer from Timbre in Hindi and in Tamil, and keep the “practice list, not a payment” line in the audio. Files: `audio/hindi-answer.wav` (28s) and `audio/tamil-answer.wav` (32s). Prisma read the Hindi file back as the practice-list answer, including Rs 2,00,000. Timbre’s WAV sizes are rewritten before the browser plays them.
- [x] Rehearse the 20 memories: Timbre speaks, Prisma listens, once clean and once as a noisy 8 kHz line. Clean: right record 12/12, amount 19/19, refusal 5/5. Noisy: 10/12, 17/19, 5/5. Prisma writes Devanagari, and the ranker folds it back to Latin. This is not acted audio. Files are in `audio/rehearsal/`.

## Still to do

- [x] Speak the 20 memories as a caller in Timbre’s Yashvi at speed 0.86, and score them the same way as the rehearsal. Synthetic, not a microphone. Clean: right record 12/12, amount 17/19, refusal 5/5. Noisy 8 kHz: 11/12, 10/19, 5/5. Ganpat Rao on the noisy line came back as गणपत राव, and the record matched (the rehearsal heard जानपतरा and refused). Tularam Verma came back as तुलाराम वर्मा, amount 5,00,000, and the record matched (the rehearsal heard सुलरम and refused). The slower caller loses more amount words on the phone line than Poorvi did: “do lakh” often returns as दूल्हा. Files are in `audio/acted/`.
- [ ] Run Evon v3.3. Checked 17 October 2026. This machine has an NVIDIA GeForce RTX 5070 Laptop GPU with 8151 MiB. The model card ships BF16 weights and lists NVIDIA H100 80GB, H200, or A100. The weights stay unloaded. `yaad/evon.py` still raises, and the screen stays labelled local. https://huggingface.co/gnani/gnani-evon-v3.3-30B-A3B
- [x] Score the three thin memories as one question kept, 3/3. Unchosen cards now say “not chosen”, including Alwar at Rs 20,000 and Sita Ram. API tests lock an empty memory, the local engine, Evon not-loaded, one question, and a refusal. 23 tests passed. Checked in headless Chrome: the sample keeps the Khairthal life policy and marks the other two not chosen; a vague memory asks and chooses neither; an unknown call is refused.
- [x] Cut the 60-second film: the policy-number form, the sentence, the Rs 20,000 and Sita Ram cards going grey, Timbre, then the banner and the two hashtags. `film/yaad-60.mp4` is 1920×1080, 24 fps, duration 60.00s. Hindi Timbre (`audio/hindi-answer.wav`, 28.09s) starts at 21.91s. No music. The beat sheet is `film/CUT.txt`.
- [ ] Post the film, tag @GnaniAi, keep it live, then send the entry before 11:59 PM IST on 10 November 2026. The LinkedIn post, the X post, and the Real Deal write-up are in `ENTRY.md`. They are not published. The submission form arrives by email after registration, and the post has to be live before that form is sent.
