// Sends the input to POST /api/tashkil and shows the result (contracts/ui.md).
// The input box is never changed by the page.
"use strict";

const input = document.getElementById("input");
const result = document.getElementById("result");
const button = document.getElementById("add-vowels");
const copyButton = document.getElementById("copy");
const copied = document.getElementById("copied");
const counter = document.getElementById("counter");
const message = document.getElementById("message");
const messageEn = document.getElementById("message-en");
const messageAr = document.getElementById("message-ar");

// Same limit as MAX_LENGTH in text.py. Only used for the live counter: the server decides.
const LIMIT = 2000;

const NETWORK_ERROR = {
  en: "Could not reach Arabic Helper. Is it still running?",
  ar: "تعذّر الاتصال بمساعد العربية. هل ما زال يعمل؟",
};

// Counts characters the way the server does (code points, including marks and spaces).
function updateCounter() {
  const length = [...input.value].length;
  counter.textContent = `${length.toLocaleString("en")} / ${LIMIT.toLocaleString("en")}`;
  counter.classList.toggle("over", length > LIMIT);
}

function showMessage(text) {
  messageEn.textContent = text.en;
  messageAr.textContent = text.ar;
  message.hidden = false;
}

function clearMessage() {
  message.hidden = true;
}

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
      clearMessage();
    } else if (body.message) {
      // empty, no_arabic, too_long or error: the input and the result box are left as they are.
      showMessage(body.message);
    }
  } catch (error) {
    showMessage(NETWORK_ERROR);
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

input.addEventListener("input", updateCounter);
button.addEventListener("click", addVowels);
copyButton.addEventListener("click", copyResult);

updateCounter();
