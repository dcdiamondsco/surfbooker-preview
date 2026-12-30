/* Same interaction as the Rwts menus: one open section, click again to close,
   Escape closes, keyboard activation moves focus to the panel. Without JS the
   details elements stay in the page. */
(() => {
  document.querySelectorAll(".venue-menus").forEach((section, sectionIndex) => {
    const shell = section.querySelector(".food-shell") || section;
    const menus = Array.from(section.querySelectorAll("details.rwts-details"));
    const entries = menus.map((menu) => ({
      menu,
      summary: menu.querySelector("summary"),
      body: menu.querySelector(".rwts-details-body")
    }));
    if (!entries.length || entries.some(({summary, body}) => !summary || !body)) return;
    const panel = document.createElement("div");
    panel.id = "venue-menu-panel-" + (sectionIndex + 1);
    panel.className = "rwts-menu-panel";
    panel.setAttribute("role", "region");
    panel.tabIndex = -1;
    panel.hidden = true;
    let active = null;
    const close = () => {
      if (active) active.setAttribute("aria-expanded", "false");
      active = null;
      panel.replaceChildren();
      panel.hidden = true;
      panel.removeAttribute("aria-labelledby");
    };
    entries.forEach(({menu, summary, body}, index) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "rwts-menu-trigger";
      button.id = "venue-menu-trigger-" + (sectionIndex + 1) + "-" + (index + 1);
      button.textContent = summary.textContent;
      button.setAttribute("aria-controls", panel.id);
      button.setAttribute("aria-expanded", "false");
      button.addEventListener("click", (event) => {
        const wasActive = active === button;
        close();
        if (wasActive) return;
        active = button;
        button.setAttribute("aria-expanded", "true");
        panel.setAttribute("aria-labelledby", button.id);
        panel.replaceChildren(...Array.from(body.childNodes, (node) => node.cloneNode(true)));
        panel.hidden = false;
        if (event.detail === 0) panel.focus();
      });
      menu.replaceWith(button);
    });
    shell.appendChild(panel);
    section.classList.add("rwts-menus-enhanced");
    section.addEventListener("keydown", (event) => {
      if (event.key !== "Escape" || !active) return;
      const previous = active;
      close();
      previous.focus();
      event.preventDefault();
    });
  });
})();
