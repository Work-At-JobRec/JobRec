// Unit tests for the shared profile location helpers (frontend/src/utils/location.js).
// Run from frontend/:  node --test src/utils/location.test.js
import { test } from "node:test";
import assert from "node:assert/strict";

import { joinLocation, splitLocation } from "./location.js";

test("joinLocation builds City, ST", () => {
  assert.equal(joinLocation("West Lafayette", "IN"), "West Lafayette, IN");
  assert.equal(joinLocation("  West Lafayette ", "IN"), "West Lafayette, IN");
});

test("joinLocation leaves out a missing part", () => {
  assert.equal(joinLocation("West Lafayette", ""), "West Lafayette");
  assert.equal(joinLocation("", "IN"), "IN");
  assert.equal(joinLocation(null, null), "");
});

test("splitLocation reads what joinLocation writes", () => {
  assert.deepEqual(splitLocation(joinLocation("West Lafayette", "IN")), {
    city: "West Lafayette",
    state: "IN",
  });
});

test("splitLocation accepts a full state name", () => {
  assert.deepEqual(splitLocation("West Lafayette, Indiana"), { city: "West Lafayette", state: "IN" });
});

test("splitLocation keeps an old street address whole in the city box", () => {
  assert.deepEqual(splitLocation("230 Marsteller St Apt 2"), {
    city: "230 Marsteller St Apt 2",
    state: "",
  });
});
