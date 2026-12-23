// Sends the input to POST /api/tashkil and shows the result (contracts/ui.md).
// The input box is never changed by the page.
"use strict";

const input = document.getElementById("input");
const result = document.getElementById("result");
const button = document.getElementById("add-vowels");
const copyButton = document.getElementById("copy");
const copied = document.getElementById("copied");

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

// Copies the result box as it is now, including the user's edits.
async function copyResult() {
  try {
    await navigator.clipboard.writeText(result.value);
  } catch (error) {
    // The clipboard API needs a secure context; 127.0.0.1 counts, but fall back just in case.
    result.select();
    document.execCommand("copy");
    result.setSelectionRange(result.value.length, result.value.length);
  }
  copied.hidden = false;
  clearTimeout(copyResult.timer);
  copyResult.timer = setTimeout(() => {
    copied.hidden = true;
  }, 2000);
}

button.addEventListener("click", addVowels);
copyButton.addEventListener("click", copyResult);
