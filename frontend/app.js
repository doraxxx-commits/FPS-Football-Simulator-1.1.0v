const API = "/api";

const screens = ["home", "club", "world", "profile"];
let currentState = null;

const $ = (id) => document.getElementById(id);

// ---------- nawigacja dolnego menu (punkt 43) ----------
function showScreen(name) {
  screens.forEach((s) => $(`screen-${s}`).classList.toggle("hidden", s !== name));
  document.querySelectorAll(".nav-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.screen === name);
  });
  if (name === "club") loadSquad();
  if (name === "world") loadTable();
}

document.querySelectorAll(".nav-btn").forEach((btn) => {
  btn.addEventListener("click", () => showScreen(btn.dataset.screen));
});

// ---------- tworzenie kariery ----------
$("create-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    firstName: $("firstName").value.trim() || "Mateusz",
    lastName: $("lastName").value.trim() || "Kowalski",
    position: $("position").value,
    country: "Polska",
  };
  const res = await fetch(`${API}/career/create`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const state = await res.json();
  applyState(state);
  $("screen-onboarding").classList.add("hidden");
  $("bottom-nav").classList.remove("hidden");
  showScreen("home");
});

// ---------- rozegranie kolejki ----------
$("btn-simulate").addEventListener("click", async () => {
  const btn = $("btn-simulate");
  btn.disabled = true;
  btn.textContent = "TRWA MECZ...";
  const res = await fetch(`${API}/match/simulate`, { method: "POST" });
  const state = await res.json();
  applyState(state);
  btn.disabled = false;
  btn.textContent = "ROZEGRAJ KOLEJKĘ";
});

// ---------- render stanu na ekranie HOME ----------
function applyState(state) {
  if (state.error) return;
  currentState = state;

  $("home-club").textContent = state.club.name;
  $("home-name").textContent = state.player.fullName;
  $("home-meta").textContent = `${state.player.age} lat • ${state.player.position} • ${state.club.name}`;
  $("home-ovr").textContent = state.player.ovr;

  $("bar-form").style.width = `${state.player.form}%`;
  $("bar-condition").style.width = `${state.player.condition}%`;

  const statusLabels = {
    starting_xi: "🟢 Jesteś w podstawowym składzie na najbliższy mecz.",
    bench: "🟡 Jesteś na ławce rezerwowych.",
    out_of_squad: "🔴 Nie znalazłeś się w kadrze meczowej.",
  };
  $("squad-status").textContent = state.player.isInjured
    ? "🏥 Jesteś kontuzjowany — nie możesz teraz grać."
    : statusLabels[state.player.squadStatus] || "";

  if (state.isSeasonFinished) {
    $("ticket").classList.add("hidden");
    $("news-line").textContent = "Sezon zakończony! Wróć w kolejnym oknie transferowym.";
  } else if (state.nextFixture) {
    $("ticket").classList.remove("hidden");
    $("ticket-matchday").textContent = `${state.matchday} / ${state.totalMatchdays}`;
    $("ticket-home").textContent = state.nextFixture.home;
    $("ticket-away").textContent = state.nextFixture.away;
  }

  if (state.lastMatchResult) {
    $("last-result").classList.remove("hidden");
    $("last-result").textContent = `WYNIK: ${state.lastMatchResult}`;
    $("news-line").textContent = `Rozegrano kolejkę ${state.matchday - 1}. Sprawdź tabelę w zakładce ŚWIAT.`;
  }

  renderProfile(state);
}

function renderProfile(state) {
  $("profile-card").textContent =
    `${state.player.fullName}\n` +
    `Pozycja: ${state.player.position}\n` +
    `Wiek: ${state.player.age}\n` +
    `OVR: ${state.player.ovr}  (potencjał: ${state.player.potential})\n` +
    `Forma: ${state.player.form}\n` +
    `Kondycja: ${state.player.condition}\n` +
    `Klub: ${state.club.name} (siła ${state.club.strength})\n` +
    `Miejsce w tabeli: ${state.club.leaguePosition ?? "—"}`;
}

// ---------- zakładka KLUB ----------
async function loadSquad() {
  const res = await fetch(`${API}/squad`);
  const data = await res.json();
  if (data.error) return;

  const row = (p) => {
    const el = document.createElement("div");
    el.className = "squad-row" + (p.isUser ? " squad-row--user" : "");
    el.innerHTML =
      `<span class="squad-row__pos">${p.position}</span>` +
      `<span class="squad-row__name">${p.fullName}${p.isUser ? " (Ty)" : ""}</span>` +
      `<span class="squad-row__ovr">${p.ovr}</span>`;
    return el;
  };

  for (const [listId, key] of [
    ["list-starting", "startingXi"],
    ["list-bench", "bench"],
    ["list-out", "outOfSquad"],
  ]) {
    const container = $(listId);
    container.innerHTML = "";
    data[key].forEach((p) => container.appendChild(row(p)));
  }
}

// ---------- zakładka ŚWIAT (tabela) ----------
async function loadTable() {
  const res = await fetch(`${API}/table`);
  const rows = await res.json();
  const tbody = $("table-body");
  tbody.innerHTML = "";
  rows.forEach((r) => {
    const tr = document.createElement("tr");
    if (r.isPlayerClub) tr.classList.add("is-player-club");
    tr.innerHTML =
      `<td>${r.position}</td><td>${r.club}</td><td>${r.played}</td>` +
      `<td>${r.points}</td><td>${r.goalDifference > 0 ? "+" : ""}${r.goalDifference}</td>`;
    tbody.appendChild(tr);
  });
}
