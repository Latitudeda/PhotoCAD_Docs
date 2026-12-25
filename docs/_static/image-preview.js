(() => {
  const images = document.querySelectorAll("img.preview-image");
  if (!images.length || !window.HTMLDialogElement) return;

  const dialog = document.createElement("dialog");
  dialog.className = "image-preview";
  dialog.setAttribute("aria-label", "Image preview");
  const close = document.createElement("button");
  close.type = "button";
  close.textContent = "×";
  close.setAttribute("aria-label", "Close preview");
  const enlarged = new Image();
  dialog.append(close, enlarged);
  document.body.append(dialog);
  close.onclick = () => dialog.close();
  dialog.onclick = event => {
    if (event.target === dialog) dialog.close();
  };

  for (const image of images) {
    image.tabIndex = 0;
    image.setAttribute("role", "button");
    image.setAttribute("aria-haspopup", "dialog");
    image.onclick = () => {
      enlarged.src = image.src;
      enlarged.alt = image.alt;
      dialog.showModal();
    };
    image.onkeydown = event => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        image.click();
      }
    };
  }
})();
