document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-confirm]").forEach((formOrButton) => {
    formOrButton.addEventListener("click", (event) => {
      const message = formOrButton.getAttribute("data-confirm");
      if (message && !window.confirm(message)) event.preventDefault();
    });
  });
});
