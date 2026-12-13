if (navigator.clipboard?.writeText) {
  for (const button of document.querySelectorAll("[data-copy-citation]")) {
    const citation = button.closest("details");
    const status = citation.querySelector("[role=status]");
    button.hidden = false;
    button.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(citation.querySelector("code").textContent);
        status.textContent = "Citation copied.";
      } catch {
        status.textContent = "Clipboard unavailable. Select the citation or download the file.";
      }
    });
  }
}
