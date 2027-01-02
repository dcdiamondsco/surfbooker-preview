/* Small map on a guide. Loads only when it is about to be seen. tools/guide_maps.py adds the markup:
   a beach guide:  <div class="guide-map" data-beach="/guides/croyde/" data-km="10" ...>   this beach and those within data-km
   an area guide:  <div class="guide-map" data-beaches="/guides/a/ /guides/b/" ...>         exactly these beaches */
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
  const overlap = (a, b) => a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
  /* "Towan Beach, Newquay" and "Whitesands Bay (Porth Mawr)" are too long for a small map. */
  const shortName = title => title.replace(/,.*| \(.*/, "");

  async function draw(box) {
    style("/vendor/leaflet/leaflet.css");
    await script("/vendor/leaflet/leaflet.js");
    await Promise.all([script("/map-places.js"), script("/surf-destinations.js")]);
    const all = window.surfbookerAllDestinations.filter(beach => beach.url);
    const home = all.find(beach => beach.url === box.dataset.beach);
    const listed = (box.dataset.beaches || "").split(" ");
    const reach = Number(box.dataset.km || 10) * 1000;
    const near = home
      ? [home, ...all.filter(beach => beach !== home && L.latLng(home.lat, home.lng).distanceTo([beach.lat, beach.lng]) <= reach)]
      : all.filter(beach => listed.includes(beach.url));
    if (!near.length) throw new Error("No beaches for this map");

    /* Fingers scroll the page past the map; the buttons and a pinch still zoom it. */
    const map = L.map(box, { scrollWheelZoom: false, dragging: !L.Browser.mobile });
    map.attributionControl.setPrefix(false);
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);
    map.fitBounds(near.map(beach => [beach.lat, beach.lng]), { padding: [44, 44], maxZoom: 13 });

    const markers = near.map(beach => {
      const current = beach === home;
      const marker = L.marker([beach.lat, beach.lng], {
        icon: window.surfbookerMap.pin(), title: beach.title, alt: beach.title,
        zIndexOffset: current ? 1000 : 0, interactive: !current, keyboard: !current
      }).addTo(map);
      if (!current) marker.on("click", () => { location.href = beach.url; })
        .on("keypress", press => { if (press.originalEvent.key === "Enter") location.href = beach.url; });
      return marker;
    });

    /* Put each name on a side where it covers no pin, no other name and stays on the map.
       A name with no room is left off until you zoom in; its pin still shows and still opens the guide. */
    const names = () => {
      const size = map.getSize();
      const pins = markers.map(marker => {
        const at = map.latLngToContainerPoint(marker.getLatLng());
        return { left: at.x - 11, right: at.x + 11, top: at.y - 34, bottom: at.y };
      });
      const placed = [{ left: 0, right: 46, top: 0, bottom: 76 }]; /* the zoom buttons */
      markers.forEach((marker, i) => {
        marker.unbindTooltip();
        const sides = [["right", 12, -18], ["left", -12, -18], ["top", 0, -34], ["bottom", 0, 0],
          ["top", 30, -34], ["top", -30, -34], ["bottom", 30, 0], ["bottom", -30, 0]];
        /* This guide's own beach is always named, even if the name has to sit over a neighbour's pin. */
        const tries = near[i] === home ? [...sides, ...sides.map(side => [...side, true])] : sides;
        for (const [direction, x, y, overPins] of tries) {
          marker.bindTooltip(shortName(near[i].title), {
            permanent: true, direction, offset: [x, y],
            className: "guide-map-name" + (near[i] === home ? " is-current" : "")
          });
          const drawn = marker.getTooltip().getElement().getBoundingClientRect(), frame = box.getBoundingClientRect();
          const spot = {
            left: drawn.left - frame.left, right: drawn.right - frame.left,
            top: drawn.top - frame.top, bottom: drawn.bottom - frame.top
          };
          const inside = spot.left >= 2 && spot.right <= size.x - 2 && spot.top >= 2 && spot.bottom <= size.y - 16;
          if (inside && !placed.some(other => overlap(spot, other)) && (overPins || !pins.some((pin, j) => j !== i && overlap(spot, pin)))) {
            placed.push(spot);
            return;
          }
          marker.unbindTooltip();
        }
      });
    };
    names();
    map.on("zoomend moveend resize", names);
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
