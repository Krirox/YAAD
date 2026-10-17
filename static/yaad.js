const SAMPLE = "My father, Ram Singh, village Khairthal. An agent used to come to the house, before Dussehra. I think it was do lakh. I don't know the company.";

const KIND = {
  life_insurance: "Life insurance",
  bank_deposit: "Bank deposit",
  mutual_fund: "Mutual fund",
};

const form = document.getElementById("memory-form");
const transcript = document.getElementById("transcript");
const statusLine = document.getElementById("status");
const results = document.getElementById("results");
const speechBlock = document.getElementById("speech-block");
const speech = document.getElementById("speech");
const searchButton = document.getElementById("search-button");
const speakButton = document.getElementById("speak-button");
const recordButton = document.getElementById("record-button");
const player = document.getElementById("player");

let lastSpeech = "";
let recorder = null;

function language() {
  return new FormData(form).get("language");
}

function setStatus(text) {
  statusLine.textContent = text;
}

function formatInr(amount) {
  const digits = String(amount);
  if (digits.length <= 3) return digits;
  const head = digits.slice(0, -3);
  const tail = digits.slice(-3);
  const groups = [];
  let rest = head;
  while (rest.length > 2) {
    groups.unshift(rest.slice(-2));
    rest = rest.slice(0, -2);
  }
  if (rest) groups.unshift(rest);
  return `${groups.join(",")},${tail}`;
}

function render(payload) {
  results.replaceChildren();
  if (payload.status === "refuse") {
    const note = document.createElement("p");
    note.textContent = "No record fits. Yaad will not guess.";
    results.append(note);
  } else {
    payload.shown.forEach((row) => {
      const card = document.createElement("article");
      card.className = row.winner ? "card winner" : "card foil";
      const title = document.createElement("h3");
      title.textContent = row.winner ? `${row.person} — this one` : `${row.person} — not chosen`;
      const meta = document.createElement("p");
      meta.textContent = `${KIND[row.kind] || row.kind} · ${row.place}, ${row.state} · Rs ${formatInr(row.amount_inr)}`;
      const why = document.createElement("p");
      why.textContent = row.winner
        ? (row.reasons.length ? `Because: ${row.reasons.join(", ")}` : "This record fits.")
        : (row.reasons.length ? `Not chosen. Close because: ${row.reasons.join(", ")}` : "Not chosen.");
      card.append(title, meta, why);
      results.append(card);
    });
  }
  lastSpeech = payload.speech;
  speech.textContent = payload.speech;
  speechBlock.hidden = false;
  player.removeAttribute("src");
  const amount = payload.spoken_amount_inr == null ? "no amount heard" : `Rs ${formatInr(payload.spoken_amount_inr)} heard`;
  setStatus(`${payload.status}. ${amount}. Search engine: ${payload.engine}.`);
}

async function searchMemory(event) {
  event.preventDefault();
  searchButton.disabled = true;
  setStatus("Searching the practice index.");
  try {
    const response = await fetch("/api/search", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ transcript: transcript.value, language: language() }),
    });
    const payload = await response.json();
    if (!response.ok) {
      setStatus(payload.detail || "The search did not run.");
      return;
    }
    render(payload);
  } catch (error) {
    setStatus("The search could not be reached.");
  } finally {
    searchButton.disabled = false;
  }
}

async function sendAudio(blob, filename) {
  const data = new FormData();
  data.set("audio_file", blob, filename);
  data.set("language", language());
  setStatus("Prisma is listening.");
  searchButton.disabled = true;
  try {
    const response = await fetch("/api/listen", { method: "POST", body: data });
    const payload = await response.json();
    if (!response.ok) {
      setStatus(payload.detail || "Prisma did not transcribe that clip.");
      return;
    }
    transcript.value = payload.transcript;
    render(payload);
  } catch (error) {
    setStatus("The recording could not be sent.");
  } finally {
    searchButton.disabled = false;
  }
}

function encodeWav(samples, sampleRate) {
  const buffer = new ArrayBuffer(44 + samples.length * 2);
  const view = new DataView(buffer);
  const write = (offset, value) => {
    for (let i = 0; i < value.length; i += 1) view.setUint8(offset + i, value.charCodeAt(i));
  };
  write(0, "RIFF");
  view.setUint32(4, 36 + samples.length * 2, true);
  write(8, "WAVE");
  write(12, "fmt ");
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, 1, true);
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  write(36, "data");
  view.setUint32(40, samples.length * 2, true);
  let offset = 44;
  for (let i = 0; i < samples.length; i += 1, offset += 2) {
    const sample = Math.max(-1, Math.min(1, samples[i]));
    view.setInt16(offset, sample < 0 ? sample * 0x8000 : sample * 0x7fff, true);
  }
  return new Blob([buffer], { type: "audio/wav" });
}

async function toggleRecord() {
  if (recorder) {
    recorder.stop();
    return;
  }
  let stream;
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  } catch (error) {
    setStatus("The microphone is not available. Type the memory, or upload a wav.");
    return;
  }
  const context = new AudioContext();
  const source = context.createMediaStreamSource(stream);
  const node = context.createScriptProcessor(4096, 1, 1);
  const chunks = [];
  node.onaudioprocess = (event) => {
    chunks.push(new Float32Array(event.inputBuffer.getChannelData(0)));
  };
  const mute = context.createGain();
  mute.gain.value = 0;
  source.connect(node);
  node.connect(mute);
  mute.connect(context.destination);
  recordButton.textContent = "Stop";
  setStatus("Recording. Stop when the sentence is finished.");
  recorder = {
    stop: async () => {
      node.disconnect();
      source.disconnect();
      stream.getTracks().forEach((track) => track.stop());
      const length = chunks.reduce((sum, chunk) => sum + chunk.length, 0);
      const samples = new Float32Array(length);
      let offset = 0;
      chunks.forEach((chunk) => {
        samples.set(chunk, offset);
        offset += chunk.length;
      });
      const sampleRate = context.sampleRate;
      recorder = null;
      recordButton.textContent = "Record";
      await context.close();
      await sendAudio(encodeWav(samples, sampleRate), "memory.wav");
    },
  };
}

async function speakAnswer() {
  if (!lastSpeech) return;
  speakButton.disabled = true;
  setStatus("Asking Timbre to speak.");
  try {
    const response = await fetch("/api/speak", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: lastSpeech, language: language() }),
    });
    if (!response.ok) {
      const payload = await response.json();
      setStatus(payload.detail || "Timbre is not connected.");
      return;
    }
    const blob = await response.blob();
    if (player.src.startsWith("blob:")) URL.revokeObjectURL(player.src);
    player.src = URL.createObjectURL(blob);
    setStatus("Timbre is ready. Press play. The banner still stands: this is not a payment.");
    try {
      await player.play();
      setStatus("Timbre is speaking. The banner still stands: this is not a payment.");
    } catch (playError) {
      setStatus("Timbre is ready. Press play. The banner still stands: this is not a payment.");
    }
  } catch (error) {
    setStatus("Timbre could not be reached.");
  } finally {
    speakButton.disabled = false;
  }
}

form.addEventListener("submit", searchMemory);
document.getElementById("sample-button").addEventListener("click", () => {
  transcript.value = SAMPLE;
  transcript.focus();
  setStatus("Sample sentence ready. Search it.");
});
recordButton.addEventListener("click", toggleRecord);
document.getElementById("audio-file").addEventListener("change", (event) => {
  const file = event.target.files[0];
  if (file) sendAudio(file, file.name);
});
speakButton.addEventListener("click", speakAnswer);

fetch("/api/health")
  .then((response) => response.json())
  .then((health) => {
    const engines = document.getElementById("engines");
    engines.textContent = `50 practice records. Search: ${health.search}. Evon: ${health.evon}. Prisma: ${health.prisma}. Timbre: ${health.timbre}.`;
  })
  .catch(() => {});
