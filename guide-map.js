/* Small map on a beach guide: this beach and the beaches near it. Loads only when it is about to be seen.
   Markup: <div class="guide-map" data-beach="/guides/croyde/" data-km="16" role="region" aria-label="..."></div> */
(() => {
  const script = src => new Promise((done, fail) => {
    const tag = document.createElement("script");
    tag.src = src; tag.onload = done; tag.onerror = fail;
    document.head.append(tag);
  });
  const style = href => {
    const tag = document.createElement("link");
    tag.rel = "stylesheet"; tag.href = href;
    document.head.append(tag);
  };

  async function draw(box) {
    style("/vendor/leaflet/leaflet.css");
    await script("/vendor/leaflet/leaflet.js");
    await Promise.all([script("/map-places.js"), script("/surf-destinations.js")]);
    const all = window.surfbookerAllDestinations;
    const home = all.find(beach => beach.url === box.dataset.beach);
    const here = L.latLng(home.lat, home.lng);
    const reach = Number(box.dataset.km || 16) * 1000;
    const near = all.filter(beach => beach.url && here.distanceTo([beach.lat, beach.lng]) <= reach);

    /* Fingers scroll the page past the map; the buttons and a pinch still zoom it. */
    const map = L.map(box, { scrollWheelZoom: false, dragging: !L.Browser.mobile });
    map.attributionControl.setPrefix(false);
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);
    map.fitBounds(near.map(beach => [beach.lat, beach.lng]), { padding: [44, 44], maxZoom: 13 });

    near.forEach(beach => {
      const current = beach === home;
      const marker = L.marker([beach.lat, beach.lng], {
        icon: window.surfbookerMap.pin(), title: beach.title, alt: beach.title,
        zIndexOffset: current ? 1000 : 0, interactive: !current, keyboard: !current
      }).addTo(map);
      const left = beach.lng < home.lng || current;
      marker.bindTooltip(beach.title, {
        permanent: true, direction: left ? "left" : "right", offset: [left ? -12 : 12, -18],
        className: "guide-map-name" + (current ? " is-current" : "")
      });
      if (!current) marker.on("click", () => { location.href = beach.url; });
    });
  }

  document.querySelectorAll(".guide-map").forEach(box => {
    const start = () => draw(box).catch(() => box.remove());
    if (!("IntersectionObserver" in window)) return start();
    const watch = new IntersectionObserver(seen => {
      if (seen.some(entry => entry.isIntersecting)) { watch.disconnect(); start(); }
    }, { rootMargin: "400px" });
    watch.observe(box);
  });
})();
