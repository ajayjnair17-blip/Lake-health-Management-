
import { useEffect, useMemo, useState } from "react";
import { MapContainer, TileLayer, Marker, Popup, useMap } from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import "./LakeMap.css";

const STORAGE_KEY = "ecolake_lakes";

const referenceLakes = [
  { id: "ref-vembanad", name: "Vembanad Lake", district: "Alappuzha", latitude: 9.58333, longitude: 76.41666, type: "Reference location" },
  { id: "ref-ashtamudi", name: "Ashtamudi Lake", district: "Kollam", latitude: 8.98333, longitude: 76.59999, type: "Reference location" },
  { id: "ref-sasthamkotta", name: "Sasthamkotta Lake", district: "Kollam", latitude: 9.03, longitude: 76.63, type: "Reference location" },
  { id: "ref-kayankulam", name: "Kayamkulam Kayal", district: "Alappuzha", latitude: 9.1667, longitude: 76.4667, type: "Reference location" },
  { id: "ref-paravur", name: "Paravur Lake", district: "Kollam", latitude: 8.813, longitude: 76.671, type: "Reference location" },
  { id: "ref-biyyam", name: "Biyyam Kayal", district: "Malappuram", latitude: 10.75, longitude: 75.93, type: "Reference location" },
];

const districts = [
  "All Districts", "Alappuzha", "Kollam", "Kottayam",
  "Ernakulam", "Thrissur", "Malappuram", "Kasaragod",
  "Kannur", "Kozhikode", "Thiruvananthapuram",
  "Pathanamthitta", "Idukki", "Palakkad", "Wayanad"
];

const lakeIcon = new L.DivIcon({
  className: "lake-map-marker",
  html: '<div class="lake-marker-dot"></div>',
  iconSize: [22, 22],
  iconAnchor: [11, 11],
});

function MapFocus({ lake }) {
  const map = useMap();

  useEffect(() => {
    if (lake) {
      map.flyTo([lake.latitude, lake.longitude], 11, { duration: 1 });
    }
  }, [lake, map]);

  return null;
}

function readRegisteredLakes() {
  try {
    const data = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
    return Array.isArray(data) ? data : [];
  } catch {
    return [];
  }
}

export default function LakeMap() {
  const [registered, setRegistered] = useState(readRegisteredLakes);
  const [district, setDistrict] = useState("All Districts");
  const [search, setSearch] = useState("");
  const [selected, setSelected] = useState(null);

  useEffect(() => {
    const refresh = () => setRegistered(readRegisteredLakes());
    window.addEventListener("storage", refresh);
    window.addEventListener("focus", refresh);
    return () => {
      window.removeEventListener("storage", refresh);
      window.removeEventListener("focus", refresh);
    };
  }, []);

  const userLakes = useMemo(() => registered.map((lake, index) => ({
    id: String(lake.id ?? `registered-${index}`),
    name: lake.name || lake.lakeName || "Unnamed lake",
    district: lake.district || "",
    latitude: Number(lake.latitude),
    longitude: Number(lake.longitude),
    type: "Registered lake",
  })).filter(lake =>
    Number.isFinite(lake.latitude) &&
    Number.isFinite(lake.longitude) &&
    Math.abs(lake.latitude) <= 90 &&
    Math.abs(lake.longitude) <= 180
  ), [registered]);

  const allLakes = [...referenceLakes, ...userLakes];

  const filtered = allLakes.filter(lake =>
    (district === "All Districts" || lake.district.toLowerCase() === district.toLowerCase()) &&
    lake.name.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="lake-map-page">
      <div className="lake-map-heading">
        <div>
          <span className="map-eyebrow">GEOGRAPHICAL MONITORING</span>
          <h1>Kerala Lake Map</h1>
          <p>Explore documented lake locations and registered assessment sites.</p>
        </div>
        <div className="map-count">
          <strong>{filtered.length}</strong>
          <span>Visible locations</span>
        </div>
      </div>

      <div className="lake-map-toolbar">
        <input
          value={search}
          onChange={event => setSearch(event.target.value)}
          placeholder="Search lake name..."
        />
        <select value={district} onChange={event => setDistrict(event.target.value)}>
          {districts.map(item => <option key={item}>{item}</option>)}
        </select>
      </div>

      <div className="lake-map-legend">
        <span><i className="reference-dot" /> Reference location</span>
        <span><i className="registered-dot" /> Registered lake</span>
      </div>

      <div className="lake-map-container">
        <MapContainer center={[10.2, 76.3]} zoom={7} scrollWheelZoom>
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          {filtered.map(lake => (
            <Marker
              key={lake.id}
              position={[lake.latitude, lake.longitude]}
              icon={lake.type === "Registered lake" ? lakeIcon : new L.Icon.Default()}
              eventHandlers={{ click: () => setSelected(lake) }}
            >
              <Popup>
                <strong>{lake.name}</strong>
                <br />
                District: {lake.district || "Not specified"}
                <br />
                {lake.type}
              </Popup>
            </Marker>
          ))}
          <MapFocus lake={selected} />
        </MapContainer>
      </div>

      <div className="lake-map-list">
        <h2>Lake locations</h2>
        {filtered.length === 0 ? (
          <p>No matching lake locations found.</p>
        ) : filtered.map(lake => (
          <button key={lake.id} onClick={() => setSelected(lake)}>
            <span><strong>{lake.name}</strong><small>{lake.district} · {lake.type}</small></span>
            <span>View map ↗</span>
          </button>
        ))}
      </div>
    </div>
  );
}
