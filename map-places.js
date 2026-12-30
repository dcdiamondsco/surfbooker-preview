/* Shared by the homepage and Explore maps: the beach pins and the city names. */
(() => {
  const PIN = '<div class="surf-marker"><svg viewBox="0 0 26 34" width="26" height="34" aria-hidden="true" focusable="false"><path d="M13 32.5C13 32.5 24.5 20.6 24.5 12.8A11.5 11.5 0 0 0 1.5 12.8C1.5 20.6 13 32.5 13 32.5Z" fill="#40c1c8" stroke="#fff" stroke-width="2" stroke-linejoin="round"/><circle cx="13" cy="12.8" r="4.2" fill="#0f2a33"/></svg></div>';

  /* name, latitude, longitude, first zoom level it can show at. Most important first: when two names would
     overlap, the earlier one stays. */
  const CITIES = [
    ["London", 51.507, -0.128, 5], ["Edinburgh", 55.953, -3.188, 5], ["Cardiff", 51.482, -3.179, 5],
    ["Belfast", 54.597, -5.930, 5], ["Manchester", 53.481, -2.243, 5], ["Birmingham", 52.480, -1.903, 5],
    ["Newcastle", 54.978, -1.618, 5], ["Bristol", 51.455, -2.588, 5], ["Glasgow", 55.864, -4.252, 5],
    ["Exeter", 50.726, -3.527, 6], ["Plymouth", 50.371, -4.143, 6], ["Truro", 50.263, -5.051, 6],
    ["Swansea", 51.621, -3.944, 6], ["Inverness", 57.478, -4.225, 6], ["Aberdeen", 57.150, -2.094, 6],
    ["Leeds", 53.801, -1.549, 6], ["Liverpool", 53.408, -2.992, 6], ["Norwich", 52.630, 1.297, 6],
    ["Southampton", 50.910, -1.404, 6], ["York", 53.960, -1.087, 6], ["Brighton", 50.822, -0.137, 6],
    ["Derry", 54.997, -7.309, 6], ["Carlisle", 54.893, -2.933, 6], ["Dundee", 56.462, -2.970, 6],
    ["St Davids", 51.882, -5.269, 7], ["Bangor", 53.228, -4.129, 7], ["Newport", 51.588, -2.998, 7],
    ["Bath", 51.381, -2.359, 7], ["Portsmouth", 50.820, -1.088, 7], ["Salisbury", 51.069, -1.794, 7],
    ["Gloucester", 51.864, -2.238, 7], ["Oxford", 51.752, -1.258, 7], ["Cambridge", 52.205, 0.119, 7],
    ["Canterbury", 51.280, 1.079, 7], ["Sheffield", 53.381, -1.470, 7], ["Nottingham", 52.954, -1.158, 7],
    ["Leicester", 52.637, -1.140, 7], ["Hull", 53.746, -0.337, 7], ["Lincoln", 53.231, -0.540, 7],
    ["Durham", 54.776, -1.576, 7], ["Sunderland", 54.906, -1.381, 7], ["Perth", 56.396, -3.437, 7],
    ["Stirling", 56.117, -3.937, 7], ["Lancaster", 54.047, -2.801, 7], ["Chester", 53.191, -2.892, 7],
    ["Winchester", 51.063, -1.308, 8], ["Wells", 51.209, -2.647, 8], ["Worcester", 52.193, -2.221, 8],
    ["Hereford", 52.056, -2.716, 8], ["Armagh", 54.350, -6.653, 8], ["Peterborough", 52.574, -0.242, 8]
  ];

  const overlaps = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];

  function addCities(map) {
    const cities = CITIES.map(([name, lat, lng, zoom]) => ({
      zoom,
      marker: L.marker([lat, lng], {
        icon: L.divIcon({ className: "map-city", html: `<i></i><span>${name}</span>`, iconSize: [0, 0], iconAnchor: [0, 0] }),
        interactive: false, keyboard: false, zIndexOffset: -10000
      }).addTo(map)
    }));

    const layout = () => {
      const zoom = map.getZoom();
      const scale = zoom <= 5 ? .56 : zoom === 6 ? .76 : 1;
      const taken = [];
      map.eachLayer(layer => {
        const element = layer instanceof L.Marker && layer.getElement();
        if (!element || element.classList.contains("map-city")) return;
        const { x, y } = map.latLngToLayerPoint(layer.getLatLng());
        const label = element.querySelector(".county-map-label");
        taken.push(label ? [x, y, x + label.offsetWidth, y + label.offsetHeight]
          : [x - 13 * scale, y - 34 * scale, x + 13 * scale, y]);
      });
      cities.forEach(({ marker, zoom: from }) => {
        const element = marker.getElement();
        if (!element) return;
        element.classList.remove("is-shown");
        if (zoom < from) return;
        const text = element.querySelector("span");
        const { x, y } = map.latLngToLayerPoint(marker.getLatLng());
        const w = text.offsetWidth, h = text.offsetHeight;
        const spots = [[7, -h / 2], [-w - 7, -h / 2], [-w / 2, -h - 5], [-w / 2, 5]];
        for (const [dx, dy] of spots) {
          const box = [Math.min(x + dx, x - 4), Math.min(y + dy, y - 4), Math.max(x + dx + w, x + 4), Math.max(y + dy + h, y + 4)];
          if (taken.some(other => overlaps(box, other))) continue;
          taken.push(box);
          text.style.transform = `translate(${Math.round(dx)}px, ${Math.round(dy)}px)`;
          element.classList.add("is-shown");
          break;
        }
      });
    };

    let queued = 0;
    const queue = () => { cancelAnimationFrame(queued); queued = requestAnimationFrame(layout); };
    map.on("zoomend", queue);
    map.on("layeradd", event => { if (event.layer instanceof L.Marker) queue(); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(queue);
    queue();
  }

  window.surfbookerMap = {
    pin: () => L.divIcon({ className: "surf-marker-wrap", html: PIN, iconSize: [26, 34], iconAnchor: [13, 33], popupAnchor: [0, -30] }),
    addCities
  };
})();
