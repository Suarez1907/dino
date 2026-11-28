import assert from "node:assert/strict";
import { existsSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import test from "node:test";
import { resolveFeeding } from "../src/care-rules.js";

const animals = JSON.parse(readFileSync(new URL("../src/animals.json", import.meta.url), "utf8"));
const modelPath = (id) => fileURLToPath(new URL(`../public/models/animals/${id}.glb`, import.meta.url));
const allowedFoods = new Set(["leaf", "fruit", "fish", "carrot", "hay", "bamboo", "meat"]);
const allowedZones = new Set(["savannah", "jungle", "polar", "wetlands", "forest", "farm"]);

test("the zoo catalog has 30 unique animals across six habitats", () => {
  assert.equal(animals.length, 30);
  assert.equal(new Set(animals.map((animal) => animal.id)).size, 30);
  assert.deepEqual(new Set(animals.map((animal) => animal.zone)), allowedZones);
  for (const zone of allowedZones) {
    assert.equal(animals.filter((animal) => animal.zone === zone).length, 5, `${zone} should have five animals`);
  }
});

test("every catalog animal has a matching Blender model and valid care details", () => {
  for (const animal of animals) {
    assert.ok(existsSync(modelPath(animal.id)), `missing GLB for ${animal.id}`);
    assert.ok(allowedFoods.has(animal.food), `unknown food for ${animal.id}`);
    assert.ok(animal.name && animal.diet && animal.fact, `incomplete Turkish details for ${animal.id}`);
  }
  assert.ok(existsSync(modelPath("child")), "missing child character GLB");
});

test("the correct food awards ten first-time points and three repeat points", () => {
  const giraffe = animals.find((animal) => animal.id === "giraffe");
  assert.deepEqual(resolveFeeding(giraffe, "leaf", 0), {
    correct: true,
    feeds: 1,
    points: 10,
    firstTime: true,
  });
  assert.deepEqual(resolveFeeding(giraffe, "leaf", 1), {
    correct: true,
    feeds: 2,
    points: 3,
    firstTime: false,
  });
});

test("the wrong food earns no points and leaves the animal's feed count unchanged", () => {
  const giraffe = animals.find((animal) => animal.id === "giraffe");
  assert.deepEqual(resolveFeeding(giraffe, "meat", 2), {
    correct: false,
    feeds: 2,
    points: 0,
    firstTime: false,
  });
});
