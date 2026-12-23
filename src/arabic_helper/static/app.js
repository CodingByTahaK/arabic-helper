// Sends the input to POST /api/tashkil and shows the result (contracts/ui.md).
// The input box is never changed by the page.
"use strict";

const input = document.getElementById("input");
const result = document.getElementById("result");
const button = document.getElementById("add-vowels");

async function addVowels() {
  button.disabled = true;
  try {
    const response = await fetch("/api/tashkil", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: input.value }),
    });
    const body = await response.json();
    if (body.status === "ok") {
      result.value = body.result;
    }
    // Other statuses are shown in the message area (added in T038).
  } catch (error) {
    // Network or server failure: the result box keeps its previous text.
  } finally {
    button.disabled = false;
  }
}

button.addEventListener("click", addVowels);
