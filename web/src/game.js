import animals from "./animals.json";
import { resolveFeeding } from "./care-rules.js";

const HABITATS = [
  { id: "savannah", name: "Savana", emoji: "🌾", subtitle: "Güneşli düzlükler" },
  { id: "jungle", name: "Yağmur Ormanı", emoji: "🌿", subtitle: "Yeşilin kalbi" },
  { id: "polar", name: "Kutup", emoji: "❄️", subtitle: "Buz gibi serin" },
  { id: "wetlands", name: "Sulak Alan", emoji: "🪷", subtitle: "Su kenarı dostları" },
  { id: "forest", name: "Orman", emoji: "🍃", subtitle: "Ağaçların arası" },
  { id: "farm", name: "Çiftlik", emoji: "🌻", subtitle: "Kır hayatı" },
];

const FOODS = {
  leaf: { name: "Yaprak", emoji: "🥬", color: "#80bd65" },
  fruit: { name: "Meyve", emoji: "🍎", color: "#f3a06a" },
  fish: { name: "Balık", emoji: "🐟", color: "#91c9dc" },
  carrot: { name: "Havuç", emoji: "🥕", color: "#f5b15b" },
  hay: { name: "Saman", emoji: "🌾", color: "#e8cd71" },
  bamboo: { name: "Bambu", emoji: "🎋", color: "#99c875" },
  meat: { name: "Özel yem", emoji: "🍗", color: "#e69c91" },
};
const STORAGE_KEY = "minik-hayvanat-bahcesi-v1";

function readSave() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}");
    return {
      fed: saved.fed && typeof saved.fed === "object" ? saved.fed : {},
      visits: Number(saved.visits) || 0,
      points: Number(saved.points) || 0,
    };
  } catch {
    return { fed: {}, visits: 0, points: 0 };
  }
}

function getFoodOptions(animal) {
  const ids = Object.keys(FOODS);
  const distractors = ids.filter((id) => id !== animal.food);
  const start = (animals.findIndex((item) => item.id === animal.id) * 3 + 2) % distractors.length;
  const options = [animal.food, distractors[start], distractors[(start + 3) % distractors.length]];
  return options.map((id, index) => ({ id, ...FOODS[id], order: index }));
}

function animalName(id) {
  return animals.find((animal) => animal.id === id)?.name || "hayvan";
}

export async function startGame(ui, park) {
  let activeZone = "savannah";
  let selected = animals.find((animal) => animal.id === "giraffe") || animals[0];
  let selectedFood = null;
  let modalOpen = false;
  let feedback = { type: "hint", text: "Bugün bir bakıcı yardımcısı sensin! Önce doğru yemi bul." };
  let save = readSave();
  let audioOn = true;

  function saveProgress() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(save));
  }

  function render() {
    const habitat = HABITATS.find((item) => item.id === activeZone) || HABITATS[0];
    const inHabitat = animals.filter((animal) => animal.zone === activeZone);
    const foodOptions = getFoodOptions(selected);
    const fedCount = Object.keys(save.fed).filter((id) => animals.some((item) => item.id === id)).length;
    const timesFed = save.fed[selected.id] || 0;
    const allComplete = fedCount === animals.length;
    ui.innerHTML = `
      <header class="topbar">
        <a class="brand" href="#" aria-label="Minik Hayvanat Bahçesi ana ekran">
          <span class="brand-mark" aria-hidden="true">🐾</span>
          <span class="brand-copy"><strong>Minik Hayvanat Bahçesi</strong><small>Birlikte bak, birlikte öğren</small></span>
        </a>
        <div class="top-meters">
          <div class="meter star-meter"><span class="meter-icon">★</span><span><b>${fedCount}<small> / 30</small></b><em>bakım yıldızı</em></span></div>
          <div class="meter visit-meter"><span class="meter-icon">✦</span><span><b>${save.points}</b><em>iyilik puanı</em></span></div>
          <button class="round-button sound-button" data-action="sound" aria-label="Sesi ${audioOn ? "kapat" : "aç"}">${audioOn ? "♫" : "♪"}</button>
          <button class="journal-button" data-action="collection"><span>📖</span><span>Bakıcı defterim</span></button>
        </div>
      </header>

      <aside class="habitat-panel panel">
        <div class="panel-heading"><span class="eyebrow">KEŞFET</span><h2>Hayvan alanları</h2><p>Bir bölge seç, dostlarınla tanış.</p></div>
        <div class="habitat-list">
          ${HABITATS.map((zone) => {
            const total = animals.filter((animal) => animal.zone === zone.id).length;
            const done = animals.filter((animal) => animal.zone === zone.id && save.fed[animal.id]).length;
            return `<button class="habitat-tab ${zone.id === activeZone ? "active" : ""}" data-zone="${zone.id}" aria-pressed="${zone.id === activeZone}">
              <span class="habitat-icon">${zone.emoji}</span><span class="habitat-name"><b>${zone.name}</b><small>${zone.subtitle}</small></span><span class="habitat-progress">${done}/${total}</span>
            </button>`;
          }).join("")}
        </div>
        <div class="species-heading"><span>BU ALANDA</span><span>${inHabitat.length} dost</span></div>
        <div class="species-list">
          ${inHabitat.map((animal) => `<button class="species-row ${animal.id === selected.id ? "selected" : ""}" data-animal="${animal.id}" aria-pressed="${animal.id === selected.id}">
            <span class="species-emoji">${animal.emoji}</span><span class="species-name">${animal.name}</span><span class="species-check">${save.fed[animal.id] ? "★" : "›"}</span>
          </button>`).join("")}
        </div>
        <div class="panel-foot"><span class="pulse-dot"></span><span>Bakıcı yardımcısı göreve hazır</span></div>
      </aside>

      <aside class="care-panel panel">
        <div class="care-topline"><span class="live-pill"><i></i> ZİYARET ZAMANI</span><button class="round-button surprise-button" data-action="surprise" aria-label="Sürpriz hayvan seç">✦</button></div>
        <div class="animal-identity"><span class="animal-emoji">${selected.emoji}</span><div><span class="eyebrow">${habitat.name.toLocaleUpperCase("tr-TR")}</span><h1>${selected.name}</h1></div></div>
        <div class="diet-line"><span class="diet-dot"></span>${selected.diet} beslenir</div>
        <p class="animal-fact">${selected.fact}</p>
        <div class="care-divider"></div>
        <div class="feed-title"><div><span class="eyebrow">KÜÇÜK BİR İKRAM</span><h3>Ne yemeyi sever?</h3></div><span class="question-mark" title="Doğru yemi seç">?</span></div>
        <div class="food-options">
          ${foodOptions.map((food) => `<button class="food-choice ${selectedFood === food.id ? "chosen" : ""} ${feedback.type === "wrong" && selectedFood === food.id ? "wrong-choice" : ""}" data-food="${food.id}" style="--food-color:${food.color}" aria-pressed="${selectedFood === food.id}">
            <span class="food-emoji">${food.emoji}</span><span>${food.name}</span>${selectedFood === food.id ? `<i>✓</i>` : ""}
          </button>`).join("")}
        </div>
        <div class="feedback ${feedback.type}" role="status"><span class="feedback-icon">${feedback.type === "success" ? "✨" : feedback.type === "wrong" ? "💡" : "🌱"}</span><span>${feedback.text}</span></div>
        <button class="feed-button ${selectedFood ? "ready" : ""}" data-action="feed" ${selectedFood ? "" : "disabled"}>
          <span>${selectedFood ? "Yemeği ikram et" : "Önce bir yem seç"}</span><span class="feed-arrow">${selectedFood ? "→" : "· · ·"}</span>
        </button>
        <div class="animal-progress"><span>${timesFed > 0 ? `Bu dostu ${timesFed} kez besledin` : "İlk ikramını bekliyor"}</span><span>${timesFed > 0 ? "★".repeat(Math.min(timesFed, 3)) : "♡"}</span></div>
      </aside>

      <div class="scene-label"><span class="scene-label-dot"></span><span>${habitat.name}</span><i>•</i><span>${selected.name}’ın alanı</span></div>
      <button class="camera-button" data-action="camera" aria-label="Kamerayı yaklaştır">⌕</button>
      <div class="helper-note"><span class="helper-avatar">🧢</span><span><b>Bakıcı kuralı:</b> Dostlarımıza yalnızca onların özel yemini ikram ediyoruz.</span></div>

      ${feedback.type === "success" ? `<div class="celebrate" aria-live="polite"><span class="celebrate-stars">✦ ✧ ✦</span><b>Harika bir bakıcı oldun!</b><small>${selected.name} mutlu oldu</small></div>` : ""}
      ${modalOpen ? collectionMarkup(fedCount, allComplete) : ""}
    `;
  }

  function collectionMarkup(fedCount, allComplete) {
    const groups = HABITATS.map((zone) => {
      const members = animals.filter((animal) => animal.zone === zone.id);
      return `<section class="journal-group"><div class="journal-group-title"><span>${zone.emoji}</span><b>${zone.name}</b><small>${members.filter((animal) => save.fed[animal.id]).length}/${members.length}</small></div><div class="journal-grid">${members.map((animal) => `<button class="journal-animal ${save.fed[animal.id] ? "collected" : ""}" data-animal="${animal.id}"><span>${animal.emoji}</span><b>${animal.name}</b><small>${save.fed[animal.id] ? "Bakım yıldızın var" : "Tanışmayı bekliyor"}</small></button>`).join("")}</div></section>`;
    }).join("");
    return `<div class="modal-scrim" data-action="close-collection"><section class="journal-modal" role="dialog" aria-modal="true" aria-label="Bakıcı defteri" onclick="event.stopPropagation()">
      <button class="modal-close" data-action="close-collection" aria-label="Kapat">×</button>
      <div class="journal-head"><span class="journal-book">📖</span><div><span class="eyebrow">BÜYÜK ZOO GÜNLÜĞÜ</span><h2>Bakıcı defterim</h2><p>${allComplete ? "Bütün dostlarınla ilgilendin. Harika!" : `${30 - fedCount} dostla daha tanışabilirsin.`}</p></div><div class="journal-total"><b>${fedCount}<small>/30</small></b><span>yıldız</span></div></div>
      <div class="journal-content">${groups}</div>
    </section></div>`;
  }

  function playTone(success = true) {
    if (!audioOn) return;
    try {
      const AudioContextClass = window.AudioContext || window.webkitAudioContext;
      if (!AudioContextClass) return;
      const ctx = new AudioContextClass();
      const oscillator = ctx.createOscillator(); const gain = ctx.createGain();
      oscillator.type = "sine";
      oscillator.frequency.setValueAtTime(success ? 540 : 280, ctx.currentTime);
      oscillator.frequency.exponentialRampToValueAtTime(success ? 880 : 210, ctx.currentTime + 0.16);
      gain.gain.setValueAtTime(0.0001, ctx.currentTime); gain.gain.exponentialRampToValueAtTime(0.09, ctx.currentTime + 0.025); gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + 0.3);
      oscillator.connect(gain); gain.connect(ctx.destination); oscillator.start(); oscillator.stop(ctx.currentTime + 0.32);
      oscillator.onended = () => ctx.close();
    } catch { /* Audio is optional; the visual response remains available. */ }
  }

  function chooseAnimal(id) {
    const animal = animals.find((item) => item.id === id);
    if (!animal) return;
    selected = animal; activeZone = animal.zone; selectedFood = null; modalOpen = false;
    feedback = { type: "hint", text: "Bu dost için doğru ikramı seç; sana güveniyor!" };
    park.setAnimal(animal.id, animal.zone);
    park.setFood(animal.food);
    render();
  }

  ui.addEventListener("click", (event) => {
    const zoneButton = event.target.closest("[data-zone]");
    if (zoneButton) {
      activeZone = zoneButton.dataset.zone;
      const first = animals.find((animal) => animal.zone === activeZone);
      if (first) chooseAnimal(first.id);
      return;
    }
    const animalButton = event.target.closest("[data-animal]");
    if (animalButton) { chooseAnimal(animalButton.dataset.animal); return; }
    const foodButton = event.target.closest("[data-food]");
    if (foodButton) {
      selectedFood = foodButton.dataset.food;
      park.setFood(selectedFood);
      feedback = selectedFood === selected.food
        ? { type: "hint", text: `Evet! ${selected.name} bu yemi çok sever.` }
        : { type: "hint", text: `Seçtin: ${FOODS[selectedFood].name}. İstersen şimdi deneyebilirsin.` };
      render();
      return;
    }
    const action = event.target.closest("[data-action]")?.dataset.action;
    if (!action) return;
    if (action === "feed") {
      if (!selectedFood) return;
      const result = resolveFeeding(selected, selectedFood, save.fed[selected.id] || 0);
      if (!result.correct) {
        const correct = FOODS[selected.food];
        feedback = { type: "wrong", text: `Güzel deneme! ${selected.name} için ${correct.name.toLocaleLowerCase("tr-TR")} daha uygun.` };
        selectedFood = null;
        park.setFood(selected.food);
        playTone(false); render(); return;
      }
      save.fed[selected.id] = result.feeds;
      save.visits += 1;
      save.points += result.points;
      selectedFood = null;
      feedback = { type: "success", text: result.firstTime ? `${selected.name} ile tanıştın; ilk bakım yıldızın senin!` : `${selected.name} ikramını afiyetle yedi!` };
      park.setFood(selected.food); park.playFeed(); playTone(true); saveProgress(); render();
      window.setTimeout(() => { if (feedback.type === "success") { feedback = { type: "hint", text: "Yeni bir dost seçip bakım turuna devam edebilirsin." }; render(); } }, 2700);
      return;
    }
    if (action === "collection") { modalOpen = true; render(); return; }
    if (action === "close-collection") { modalOpen = false; render(); return; }
    if (action === "surprise") {
      const unvisited = animals.filter((animal) => !save.fed[animal.id]);
      const pool = unvisited.length ? unvisited : animals;
      chooseAnimal(pool[Math.floor(Math.random() * pool.length)].id); return;
    }
    if (action === "sound") { audioOn = !audioOn; render(); return; }
    if (action === "camera") { park.setCameraMode("closer"); window.setTimeout(() => park.setCameraMode("farther"), 1800); }
  });

  ui.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && modalOpen) { modalOpen = false; render(); }
    if (event.key >= "1" && event.key <= "3") {
      const option = getFoodOptions(selected)[Number(event.key) - 1];
      if (option) { selectedFood = option.id; park.setFood(selectedFood); render(); }
    }
  });

  render();
}
