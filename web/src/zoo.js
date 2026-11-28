import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

const ASSET_BASE = `${import.meta.env.BASE_URL}models/animals/`;
const ZONES = {
  savannah: { sky: "#d2e9d8", ground: "#93bd79", far: "#dce8c3", accent: "#dba85e" },
  jungle: { sky: "#c8e3ce", ground: "#70a66d", far: "#b5d0a2", accent: "#398a58" },
  polar: { sky: "#cfe6ec", ground: "#d7ecee", far: "#eaf4f1", accent: "#81b9c5" },
  wetlands: { sky: "#c5e2dc", ground: "#83b28b", far: "#d6e6bf", accent: "#64aab0" },
  forest: { sky: "#cee0c5", ground: "#83a96e", far: "#d8dfb8", accent: "#628957" },
  farm: { sky: "#dce9cf", ground: "#a9c67e", far: "#f2e5c1", accent: "#d8a766" },
};

const cache = new Map();
const loader = new GLTFLoader();
const mat = (color, roughness = 0.88, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness, ...extra });

function mesh(geometry, material, position, scale = [1, 1, 1], rotation = [0, 0, 0]) {
  const item = new THREE.Mesh(geometry, material);
  item.position.set(...position);
  item.scale.set(...scale);
  item.rotation.set(...rotation);
  item.castShadow = true;
  item.receiveShadow = true;
  return item;
}

function blob(parent, color, pos, scale, rotation = [0, 0, 0]) {
  const item = mesh(new THREE.SphereGeometry(1, 16, 12), mat(color), pos, scale, rotation);
  parent.add(item);
  return item;
}

function makeTree(x, z, scale = 1, variant = 0) {
  const tree = new THREE.Group();
  tree.position.set(x, 0, z);
  tree.scale.setScalar(scale);
  const trunk = mesh(new THREE.CylinderGeometry(0.14, 0.23, 1.45, 7), mat("#8b5d3b"), [0, 0.72, 0]);
  tree.add(trunk);
  const shades = ["#4a9b62", "#65a765", "#77ae6b", "#538f5e"];
  for (let i = 0; i < 3; i += 1) {
    const crown = mesh(new THREE.IcosahedronGeometry(0.73 - i * 0.07, 1), mat(shades[(variant + i) % shades.length]), [Math.sin(i * 2.1) * 0.23, 1.52 + i * 0.31, Math.cos(i * 2.1) * 0.18], [1, 0.84, 0.92]);
    tree.add(crown);
  }
  return tree;
}

function makeCactus(x, z, scale = 1) {
  const cactus = new THREE.Group();
  cactus.position.set(x, 0, z);
  cactus.scale.setScalar(scale);
  const green = mat("#4d9467");
  cactus.add(mesh(new THREE.CapsuleGeometry(0.19, 0.85, 4, 8), green, [0, 0.64, 0]));
  cactus.add(mesh(new THREE.CapsuleGeometry(0.10, 0.40, 4, 8), green, [0.25, 0.76, 0], [1, 1, 1], [0, 0, -0.95]));
  cactus.add(mesh(new THREE.CapsuleGeometry(0.10, 0.30, 4, 8), green, [-0.22, 0.93, 0], [1, 1, 1], [0, 0, 0.92]));
  return cactus;
}

function makeRock(x, z, scale, color = "#b1c1bd") {
  const rock = mesh(new THREE.DodecahedronGeometry(0.7, 0), mat(color), [x, 0.38 * scale, z], [scale, scale * 0.72, scale * 0.9]);
  return rock;
}

function makeFlower(x, z, color, scale = 1) {
  const group = new THREE.Group();
  group.position.set(x, 0, z);
  const stem = mesh(new THREE.CylinderGeometry(0.025, 0.03, 0.45, 6), mat("#4b8c52"), [0, 0.22, 0]);
  group.add(stem);
  blob(group, color, [0, 0.48, 0], [0.11 * scale, 0.11 * scale, 0.11 * scale]);
  return group;
}

function fence(scene, x1, x2, z, color = "#9a6a42", y = 0.58) {
  const wood = mat(color, 0.9);
  const count = Math.max(2, Math.floor((x2 - x1) / 0.9));
  for (let i = 0; i <= count; i += 1) {
    const x = THREE.MathUtils.lerp(x1, x2, i / count);
    scene.add(mesh(new THREE.CylinderGeometry(0.055, 0.075, 0.86, 7), wood, [x, 0.43, z]));
  }
  for (const railY of [0.36, y]) {
    const rail = mesh(new THREE.BoxGeometry(x2 - x1, 0.10, 0.12), wood, [(x1 + x2) / 2, railY, z]);
    scene.add(rail);
  }
}

function makeCloud(x, y, z, scale) {
  const group = new THREE.Group();
  group.position.set(x, y, z);
  group.scale.setScalar(scale);
  const cloudMat = mat("#f8fbf3", 1);
  for (const [px, py, pz, sx, sy, sz] of [[0,0,0,1,0.38,0.55],[0.52,0.08,0.03,0.68,0.52,0.55],[-0.50,0.04,-0.02,0.70,0.43,0.52]]) {
    group.add(mesh(new THREE.SphereGeometry(0.72, 12, 9), cloudMat, [px, py, pz], [sx, sy, sz]));
  }
  return group;
}

function createFoodDish(scene) {
  const dish = new THREE.Group();
  dish.name = "food-dish";
  dish.position.set(0.88, 0, 2.5);
  const ceramic = mat("#fff7e8", 0.35);
  const rim = mesh(new THREE.CylinderGeometry(0.43, 0.34, 0.12, 24), ceramic, [0, 0.14, 0]);
  const inside = mesh(new THREE.CylinderGeometry(0.31, 0.28, 0.045, 20), mat("#d7b88d"), [0, 0.21, 0]);
  dish.add(rim, inside);
  const food = new THREE.Group();
  food.name = "food-item";
  dish.add(food);
  scene.add(dish);
  return { dish, food };
}

function drawFood(group, id) {
  group.clear();
  const materials = {
    leaf: mat("#4d9b54"), fruit: mat("#eb7950"), fish: mat("#75aeca"), carrot: mat("#f28b3e"), hay: mat("#d8b44e"), bamboo: mat("#78a94c"), meat: mat("#c97868"),
  };
  const m = materials[id] || materials.fruit;
  if (id === "leaf" || id === "bamboo") {
    for (let i = 0; i < 3; i += 1) {
      const leaf = mesh(new THREE.SphereGeometry(0.20, 10, 8), m, [(i - 1) * 0.16, 0.36 + (i % 2) * 0.06, (i % 2 ? 0.07 : -0.07)], [0.58, 0.17, 1.2], [0, 0, (i - 1) * 0.32]);
      group.add(leaf);
    }
    if (id === "bamboo") group.add(mesh(new THREE.CylinderGeometry(0.05, 0.06, 0.62, 8), mat("#b6cf6c"), [0, 0.38, 0.02], [1, 1, 1], [0, 0, Math.PI / 2]));
  } else if (id === "fish") {
    group.add(mesh(new THREE.SphereGeometry(0.2, 12, 9), m, [0, 0.36, 0], [1.25, 0.42, 0.75]));
    group.add(mesh(new THREE.ConeGeometry(0.13, 0.28, 6), mat("#f6cf77"), [0.30, 0.36, 0], [1, 0.72, 0.7], [0, 0, Math.PI / 2]));
    blob(group, "#fff7e7", [-0.10, 0.40, 0.10], [0.04, 0.04, 0.035]);
    blob(group, "#28323b", [-0.11, 0.40, 0.128], [0.02, 0.02, 0.018]);
  } else if (id === "carrot") {
    group.add(mesh(new THREE.ConeGeometry(0.14, 0.62, 8), m, [0, 0.38, 0], [1, 1, 1], [Math.PI, 0, 0]));
    blob(group, "#63a656", [0, 0.75, 0], [0.09, 0.12, 0.07]);
  } else if (id === "hay") {
    for (let i = 0; i < 6; i += 1) {
      const straw = mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.62, 5), mat(i % 2 ? "#d9b34e" : "#ebcf77"), [(i % 3 - 1) * 0.10, 0.36, (Math.floor(i / 3) - 0.5) * 0.12], [1, 1, 1], [0.15 * (i % 2), 0, (i - 2) * 0.12]);
      group.add(straw);
    }
  } else if (id === "meat") {
    group.add(mesh(new THREE.TorusKnotGeometry(0.14, 0.07, 40, 8, 2, 3), m, [0, 0.38, 0], [1.1, 0.8, 0.75]));
    group.add(mesh(new THREE.CylinderGeometry(0.055, 0.055, 0.37, 8), mat("#f2d8b3"), [0.20, 0.40, 0], [1, 1, 1], [0, 0, Math.PI / 2]));
  } else {
    for (let i = 0; i < 3; i += 1) {
      const fruit = mesh(new THREE.SphereGeometry(0.15, 12, 9), m, [(i - 1) * 0.20, 0.35, (i % 2) * 0.10], [0.92, 0.94, 0.92]);
      group.add(fruit);
      group.add(mesh(new THREE.CylinderGeometry(0.018, 0.025, 0.10, 6), mat("#557d43"), [(i - 1) * 0.20, 0.50, (i % 2) * 0.10]));
    }
  }
}

function buildWorld(scene) {
  const ground = mesh(new THREE.PlaneGeometry(100, 100), mat(ZONES.savannah.ground), [0, -0.13, 0], [1, 1, 1], [-Math.PI / 2, 0, 0]);
  ground.name = "park-ground";
  scene.add(ground);
  const path = new THREE.Shape();
  path.moveTo(-20, 2.4); path.bezierCurveTo(-6, 1.1, -1.0, 3.0, 5, 2.8); path.bezierCurveTo(12, 2.5, 15, 1.0, 20, 2.2);
  path.lineTo(20, 4.0); path.bezierCurveTo(12, 3.0, 8, 4.2, 2, 4.1); path.bezierCurveTo(-5, 4.2, -10, 3.4, -20, 4.1); path.closePath();
  const walkway = new THREE.Mesh(new THREE.ShapeGeometry(path, 12), mat("#d7c39c"));
  walkway.rotation.x = -Math.PI / 2; walkway.position.y = -0.10; walkway.receiveShadow = true; scene.add(walkway);
  const plaza = mesh(new THREE.CylinderGeometry(4.15, 4.15, 0.08, 48), mat("#e4d7bc"), [0, -0.075, 0]);
  plaza.receiveShadow = true; scene.add(plaza);
  const inner = mesh(new THREE.CylinderGeometry(3.35, 3.35, 0.035, 48), mat("#cbb88f"), [0, -0.025, 0]);
  inner.receiveShadow = true; scene.add(inner);
  const flowerColors = ["#ffdb72", "#ee8ca0", "#f6f1df"];
  for (let i = 0; i < 38; i += 1) {
    const angle = i * 2.399;
    const radius = 4.8 + (i % 5) * 0.31;
    scene.add(makeFlower(Math.cos(angle) * radius, Math.sin(angle) * radius, flowerColors[i % flowerColors.length], 0.8 + (i % 3) * 0.15));
  }
  for (const [x, z, s, v] of [[-6.8,-5.6,1.2,0],[-5.8,-7.2,0.9,1],[6.6,-5.8,1.3,2],[7.1,-3.5,0.9,3],[-7.3,0.4,0.9,2],[7.6,0.8,1.0,1],[-6.6,5.7,1.15,0],[6.2,6.1,1.1,2]]) scene.add(makeTree(x,z,s,v));
  for (const z of [-3.15, -2.15]) fence(scene, -4.45, 4.45, z, "#9b714e", z === -3.15 ? 0.66 : 0.48);
  for (const x of [-4.45,4.45]) {
    for (const z of [-2.9,-1.9,-0.9]) {
      scene.add(mesh(new THREE.CylinderGeometry(0.05,0.07,0.82,7),mat("#9b714e"),[x,0.41,z]));
    }
    for (const y of [0.37,0.68]) scene.add(mesh(new THREE.BoxGeometry(0.11,0.09,3.8),mat("#9b714e"),[x,y,-1.9]));
  }
  // Decorative low-poly clouds and distant soft hills.
  for (const args of [[-7,5.4,-11,1.5],[1,6.2,-14,1.9],[8,5.1,-12,1.25]]) scene.add(makeCloud(...args));
  for (let i=0;i<10;i+=1) {
    const hill=mesh(new THREE.SphereGeometry(1,16,10),mat(i%2?"#b7cb9a":"#c5d5a7"),[(i-4.5)*3,-0.45,-14-(i%3)*1.7],[2.5,1.1,2.4]);
    hill.castShadow=false; scene.add(hill);
  }
  return { ground, plaza, inner };
}

function addHabitatDecor(scene, zone) {
  const group = new THREE.Group();
  group.name = "habitat-decor";
  if (zone === "savannah") {
    group.add(makeCactus(-5.0,-1.9,1.0), makeCactus(5.0,-1.7,0.82));
    group.add(makeRock(-5.4,1.0,1.2,"#b79c72"),makeRock(5.2,0.4,1.0,"#b79c72"));
  } else if (zone === "jungle" || zone === "forest") {
    for (const [x,z,s] of [[-5.0,-1.0,1.3],[5.2,-1.1,1.35],[-5.4,1.7,1.0],[5.5,1.8,1.0]]) group.add(makeTree(x,z,s,zone==="jungle"?0:2));
    for (let i=0;i<14;i+=1) group.add(makeFlower(Math.sin(i*4)*5.1,Math.cos(i*3)*3.7,i%2?"#f3d26e":"#f29ab1",0.65));
  } else if (zone === "polar") {
    for (const [x,z,s] of [[-5.1,-1.2,1.25],[5.2,0.3,1.15],[-4.7,2.4,0.8],[4.6,-2.5,0.9]]) group.add(makeRock(x,z,s,"#d7e7e8"));
    const pond=mesh(new THREE.CircleGeometry(2.5,32),mat("#a7d3df",0.22,{metalness:0.06}),[0,-0.06,-2.2],[1,1,0.7],[-Math.PI/2,0,0]); group.add(pond);
  } else if (zone === "wetlands") {
    const pond=mesh(new THREE.CircleGeometry(3.2,36),mat("#6bbac0",0.25,{metalness:0.04}),[0,-0.045,-2.4],[1,1,0.78],[-Math.PI/2,0,0]); group.add(pond);
    for(let i=0;i<18;i+=1){ const reed=mesh(new THREE.CylinderGeometry(0.025,0.04,0.9,5),mat(i%2?"#698b54":"#839f5b"),[(i-8.5)*0.45,0.45,-3.8+(i%3)*0.28],[1,1,1],[0,0,(i%3-1)*0.15]);group.add(reed); }
  } else if (zone === "farm") {
    for (const z of [-3.4,-2.6]) fence(group,-5.1,5.1,z,"#ae8355",0.62);
    const barn=mesh(new THREE.BoxGeometry(2.2,1.7,1.4),mat("#db7d62"),[-6.0,0.85,-3.8]);
    group.add(barn);
    const roof=mesh(new THREE.ConeGeometry(1.55,0.95,4),mat("#7e5546"),[-6.0,2.12,-3.8],[1,1,1],[0,Math.PI/4,0]); group.add(roof);
  }
  scene.add(group);
  return group;
}

async function loadModel(name) {
  if (!cache.has(name)) {
    cache.set(name, loader.loadAsync(`${ASSET_BASE}${name}.glb`).then((gltf) => gltf.scene));
  }
  return cache.get(name);
}

function cloneNamedModel(scene, name) {
  const rootName = name === "child" ? "Character__minik_bakici" : `Animal__${name}`;
  const source = scene.getObjectByName(rootName);
  return (source || scene).clone(true);
}

export function createZooScene(canvas) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false, powerPreference: "high-performance" });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.06;
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(ZONES.savannah.sky);
  scene.fog = new THREE.Fog(ZONES.savannah.sky, 20, 52);
  const camera = new THREE.PerspectiveCamera(42, 1, 0.1, 100);
  camera.position.set(7.1, 5.0, 9.8);
  camera.lookAt(0, 1.0, 0);
  const hemi = new THREE.HemisphereLight("#f2fff6", "#65724f", 2.0);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight("#fff0d0", 3.0);
  sun.position.set(-5, 10, 6); sun.castShadow = true; sun.shadow.mapSize.set(1024,1024);
  sun.shadow.camera.left=-12;sun.shadow.camera.right=12;sun.shadow.camera.top=12;sun.shadow.camera.bottom=-12;
  scene.add(sun); scene.add(sun.target);
  const fill = new THREE.DirectionalLight("#c9e9ff",0.7); fill.position.set(6,4,-7); scene.add(fill);
  const world = buildWorld(scene);
  const decor = addHabitatDecor(scene,"savannah");
  const childSpot = new THREE.Group(); childSpot.name="child-spot"; childSpot.position.set(-2.2,0,2.1); scene.add(childSpot);
  const animalSpot = new THREE.Group(); animalSpot.name="animal-spot"; animalSpot.position.set(1.55,0,-0.15); scene.add(animalSpot);
  const dish = createFoodDish(scene);
  const clouds = scene.children.filter((o)=>o.userData.cloud);
  let childModel=null; let animalModel=null; let currentId="giraffe"; let activeZone="savannah"; let zoneDecor=decor; let feedTimer=0; let idle=0; let orbit=0;
  let resizeObserver;

  function resize() {
    const width=canvas.clientWidth||window.innerWidth; const height=canvas.clientHeight||window.innerHeight;
    renderer.setSize(width,height,false); camera.aspect=width/Math.max(height,1); camera.updateProjectionMatrix();
  }
  resizeObserver=new ResizeObserver(resize); resizeObserver.observe(canvas); window.addEventListener("resize",resize); resize();

  function applyZone(zone) {
    activeZone=ZONES[zone]?zone:"savannah";
    const palette=ZONES[activeZone];
    scene.background.set(palette.sky); scene.fog.color.set(palette.sky);
    world.ground.material.color.set(palette.ground);
    world.plaza.material.color.set(activeZone==="polar"?"#e5eddf":"#e4d7bc");
    world.inner.material.color.set(palette.far);
    if (zoneDecor) scene.remove(zoneDecor);
    zoneDecor=addHabitatDecor(scene,activeZone);
  }

  async function setAnimal(id, zone) {
    currentId=id;
    applyZone(zone);
    if (animalModel) { animalSpot.remove(animalModel); animalModel=null; }
    try {
      const gltfScene=await loadModel(id);
      if (currentId!==id) return false;
      animalModel=cloneNamedModel(gltfScene,id);
      animalModel.position.set(0,0,0);
      const bounds=new THREE.Box3().setFromObject(animalModel);
      const size=bounds.getSize(new THREE.Vector3());
      const scale=2.42/Math.max(size.y,0.1);
      animalModel.scale.setScalar(scale);
      const scaledBounds=new THREE.Box3().setFromObject(animalModel);
      animalModel.position.y-=scaledBounds.min.y;
      animalSpot.add(animalModel);
      animalModel.userData.baseY=animalModel.position.y;
      return true;
    } catch (error) {
      console.warn(`Hayvan modeli yüklenemedi: ${id}`,error);
      return false;
    }
  }

  async function loadChild() {
    try {
      const gltfScene=await loadModel("child");
      childModel=cloneNamedModel(gltfScene,"child");
      const bounds=new THREE.Box3().setFromObject(childModel);
      const size=bounds.getSize(new THREE.Vector3());
      childModel.scale.setScalar(1.66/Math.max(size.y,0.1));
      const scaled=new THREE.Box3().setFromObject(childModel);
      childModel.position.y-=scaled.min.y;
      childSpot.add(childModel);
    } catch (error) { console.warn("Çocuk karakteri yüklenemedi",error); }
  }

  function setFood(id) { drawFood(dish.food,id); }
  function playFeed() { feedTimer=2.2; }
  function setCameraMode(mode) {
    if (mode==="closer") orbit=0.8;
    else if (mode==="farther") orbit=0;
    camera.position.set(7.1-orbit,5.0-orbit*0.55,9.8-orbit*1.2);
    camera.lookAt(0,1.0,0);
  }

  let previous=performance.now();
  function frame(now) {
    const dt=Math.min(0.05,(now-previous)/1000); previous=now; idle+=dt;
    if (animalModel) {
      const happy=feedTimer>0;
      if (happy) feedTimer=Math.max(0,feedTimer-dt);
      const pulse=happy?Math.sin((2.2-feedTimer)*11):Math.sin(idle*1.8)*0.025;
      animalModel.position.y=animalModel.userData.baseY+Math.max(0,pulse)*(happy?0.12:1);
      animalModel.rotation.y=Math.sin(idle*0.36)*0.08+(happy?Math.sin(idle*8)*0.08:0);
      animalModel.rotation.z=happy?Math.sin(idle*8)*0.035:0;
    }
    if (childModel) childModel.rotation.y=Math.sin(idle*0.8)*0.12;
    if (dish.food) dish.food.rotation.y=Math.sin(idle*1.1)*0.12;
    renderer.render(scene,camera);
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
  loadChild();
  setAnimal("giraffe","savannah");
  setFood("leaf");
  return { setAnimal, setFood, playFeed, setCameraMode, resize, get currentId(){return currentId;}, get renderer(){return renderer;} };
}
