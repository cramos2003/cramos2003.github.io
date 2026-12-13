(() => {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  const root = document.documentElement;
  const reticle = document.querySelector(".cursor-reticle");
  const point = document.querySelector(".cursor-point");
  const trail = document.querySelector(".cursor-trail");
  const orbit = document.querySelector(".cursor-orbit");
  const action = document.querySelector(".cursor-action");
  const tileLayer = document.querySelector(".background-tile-layer");
  const interactiveSelector = "a, button, .project-card, .service-card, .resume-preview, .placeholder";
  const tileBlockedSelector = "a, button, .project-card, .service-card, .resume-preview, .placeholder, .contact-panel";
  const gridSize = 54;
  let pointerX = -100;
  let pointerY = -100;
  let reticleX = -100;
  let reticleY = -100;
  let trailX = -100;
  let trailY = -100;
  let cursorFrame = 0;
  let activeHoverTarget = null;

  const renderCursor = () => {
    reticleX += (pointerX - reticleX) * 0.2;
    reticleY += (pointerY - reticleY) * 0.2;
    trailX += (pointerX - trailX) * 0.1;
    trailY += (pointerY - trailY) * 0.1;
    reticle.style.transform = `translate3d(${reticleX}px, ${reticleY}px, 0)`;
    point.style.transform = `translate3d(${pointerX}px, ${pointerY}px, 0)`;
    trail.style.transform = `translate3d(${trailX}px, ${trailY}px, 0)`;
    orbit.style.transform = `translate3d(${pointerX}px, ${pointerY}px, 0)`;
    const needsAnotherFrame = Math.abs(pointerX - trailX) > 0.1 || Math.abs(pointerY - trailY) > 0.1;
    cursorFrame = needsAnotherFrame ? requestAnimationFrame(renderCursor) : 0;
  };

  window.addEventListener("pointermove", (event) => {
    if (event.pointerType === "touch") return;

    pointerX = event.clientX;
    pointerY = event.clientY;
    root.classList.add("cursor-enhanced");
    root.classList.add("cursor-visible");
    const hoverTarget = event.target instanceof Element ? event.target.closest(interactiveSelector) : null;
    root.classList.toggle("cursor-hovering", Boolean(hoverTarget));
    if (hoverTarget !== activeHoverTarget) {
      activeHoverTarget = hoverTarget;
      orbit.classList.remove("is-active");
      if (hoverTarget) {
        void orbit.offsetWidth;
        orbit.classList.add("is-active");
      }
    }
    if (!cursorFrame) cursorFrame = requestAnimationFrame(renderCursor);
  }, { passive: true });

  window.addEventListener("pointerdown", (event) => {
    if (event.pointerType === "touch") return;

    action.style.left = `${event.clientX}px`;
    action.style.top = `${event.clientY}px`;
    action.classList.remove("is-active");
    void action.offsetWidth;
    action.classList.add("is-active");
  }, { passive: true });
  window.addEventListener("click", (event) => {
    if (event.target instanceof Element && event.target.closest(tileBlockedSelector)) return;

    const tile = document.createElement("span");
    const tileX = Math.floor((event.clientX + window.scrollX) / gridSize) * gridSize - window.scrollX;
    const tileY = Math.floor((event.clientY + window.scrollY) / gridSize) * gridSize - window.scrollY;
    tile.className = "background-tile-highlight";
    tile.style.left = `${tileX}px`;
    tile.style.top = `${tileY}px`;
    tile.addEventListener("animationend", () => tile.remove(), { once: true });
    tileLayer.append(tile);
  }, { passive: true });
  document.addEventListener("mouseleave", () => {
    activeHoverTarget = null;
    root.classList.remove("cursor-visible", "cursor-hovering");
  });
  window.addEventListener("blur", () => {
    activeHoverTarget = null;
    root.classList.remove("cursor-visible", "cursor-hovering");
  });
})();
