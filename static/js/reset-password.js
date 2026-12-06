(() => {
  const key = window.location.hash.slice(1);
  if (key) window.history.replaceState(null, "", window.location.pathname);

  document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("reset-password-form");
    const error = document.getElementById("reset-password-error");
    if (!error.hidden) error.focus();

    if (/^[A-Za-z0-9_-]{43}$/.test(key)) {
      const field = document.getElementById("reset-key");
      field.type = "hidden";
      field.value = key;
      document.getElementById("reset-key-entry").hidden = true;
      document.getElementById("password").focus();
    }

    const submit = form.querySelector("button[type=submit]");
    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (submit.disabled) return;
      error.hidden = true;
      submit.disabled = true;
      submit.setAttribute("aria-busy", "true");
      try {
        const response = await fetch(form.action, {
          method: "POST",
          headers: { "X-Requested-With": "XMLHttpRequest" },
          body: new URLSearchParams(new FormData(form)),
        });
        const result = await response.json();
        if (response.ok && result.success) {
          window.location.assign(result.url);
          return;
        }
        error.textContent = result.error || "Password could not be updated. Try again.";
      } catch {
        error.textContent = "Password could not be updated. Try again.";
      } finally {
        submit.disabled = false;
        submit.removeAttribute("aria-busy");
      }
      error.hidden = false;
      error.focus();
    });
  });
})();
