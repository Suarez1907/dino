import { createZooScene } from "./zoo.js";
import { startGame } from "./game.js";

const app = document.querySelector("#app");
const canvas = app.querySelector("#view");
const ui = app.querySelector("#ui");

async function boot() {
  try {
    const park = createZooScene(canvas);
    await startGame(ui, park);
    document.documentElement.dataset.ready = "1";
  } catch (error) {
    console.error(error);
    ui.innerHTML = `<section class="error-card"><span>🌿</span><h1>Parkı hazırlayamadık</h1><p>${String(error.message || error)}</p><button data-reload>Yeniden dene</button></section>`;
    ui.addEventListener("click", (event) => {
      if (event.target.closest("[data-reload]")) location.reload();
    });
  }
}

boot();
