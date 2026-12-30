import { useEffect, useState } from "react";

import WaterQuality from "./WaterQuality";
import LakeManagement from "./LakeManagement";
import CarbonEmissions from "./CarbonEmissions";
import WasteAssessment from "./WasteAssessment";
import LakeMap from "./LakeMap";

import {
  LayoutDashboard,
  Waves,
  Droplets,
  BrainCircuit,
  Cloud,
  Leaf,
  Trees,
  FileBarChart,
  Settings,
  Bell,
  Search,
  Plus,
  Activity,
  MapPin,
  ArrowUpRight,
  Menu,
  Trash2,
} from "lucide-react";

import "./App.css";

const LAKES_KEY = "ecolake_lakes";
const WATER_KEY = "ecolake_water_quality";
const WASTE_KEY = "ecolake_waste_assessments";

const navigation = [
  { name: "Dashboard", icon: LayoutDashboard },
  { name: "Lake Management", icon: Waves },
  { name: "Kerala Lake Map", icon: MapPin },
  { name: "Water Quality", icon: Droplets },
  { name: "Waste Assessment", icon: Trash2 },
  { name: "Lake Health Prediction", icon: BrainCircuit },
  { name: "Carbon Emissions", icon: Cloud },
  { name: "Biodiversity", icon: Leaf },
  { name: "Restoration", icon: Trees },
  { name: "Reports & Analytics", icon: FileBarChart },
];

function readStorage(key) {
  try {
    const value = localStorage.getItem(key);
    const parsed = value ? JSON.parse(value) : [];
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function MetricCard({ title, value, unit, icon: Icon, note }) {
  return (
    <div className="metric-card">
      <div className="metric-top">
        <span>{title}</span>
        <Icon size={21} />
      </div>

      <div className="metric-value">{value}</div>

      <div className="metric-note">{unit}</div>

      <div className="metric-bottom">{note}</div>
    </div>
  );
}

function Dashboard({ onAddLake, onOpenMap }) {
  const [lakes, setLakes] = useState(() =>
    readStorage(LAKES_KEY)
  );

  const [waterSamples, setWaterSamples] = useState(() =>
    readStorage(WATER_KEY)
  );

  const [wasteRecords, setWasteRecords] = useState(() =>
    readStorage(WASTE_KEY)
  );

  useEffect(() => {
    const refreshData = () => {
      setLakes(readStorage(LAKES_KEY));
      setWaterSamples(readStorage(WATER_KEY));
      setWasteRecords(readStorage(WASTE_KEY));
    };

    window.addEventListener("focus", refreshData);
    window.addEventListener("storage", refreshData);

    const interval = window.setInterval(refreshData, 2000);

    return () => {
      window.removeEventListener("focus", refreshData);
      window.removeEventListener("storage", refreshData);
      window.clearInterval(interval);
    };
  }, []);

  const totalLakes = lakes.length;
  const totalWaterSamples = waterSamples.length;
  const totalWasteRecords = wasteRecords.length;

  return (
    <>
      {/* DASHBOARD HEADER */}

      <div className="page-heading">
        <div>
          <span className="eyebrow">
            ECOSYSTEM MONITORING OVERVIEW
          </span>

          <h1>Lake Ecosystem Dashboard</h1>

          <p>
            Monitor lake records, water quality,
            greenhouse gas assessments and ecosystem activities.
          </p>
        </div>

        <button
          className="primary-button"
          onClick={onAddLake}
        >
          <Plus size={17} />
          Add New Lake
        </button>
      </div>

      {/* DASHBOARD METRICS */}

      <div className="metrics-grid">
        <MetricCard
          title="Lakes Monitored"
          value={totalLakes}
          unit="Registered lakes"
          icon={Waves}
          note="Lake management records"
        />

        <MetricCard
          title="Water Quality"
          value={totalWaterSamples}
          unit="Recorded samples"
          icon={Droplets}
          note="Water monitoring records"
        />

        <MetricCard
          title="Waste Assessments"
          value={totalWasteRecords}
          unit="Assessment records"
          icon={Trash2}
          note="Waste monitoring data"
        />

        <MetricCard
          title="Biodiversity Records"
          value="—"
          unit="Species observations"
          icon={Leaf}
          note="Awaiting biodiversity module"
        />
      </div>

      {/* CARBON AND WATER QUALITY */}

      <div className="section-grid">

        <section className="panel carbon-panel">
          <div className="panel-heading">
            <div>
              <span className="eyebrow">
                GREENHOUSE GAS ANALYSIS
              </span>

              <h2>Carbon Emissions & Prediction</h2>
            </div>

            <span className="status-badge">
              Model validation pending
            </span>
          </div>

          <div className="gas-grid">
            <div className="gas-card">
              <Cloud size={22} />
              <span>Carbon dioxide</span>
              <strong>—</strong>
              <small>CO₂ observations</small>
            </div>

            <div className="gas-card">
              <Activity size={22} />
              <span>Methane</span>
              <strong>—</strong>
              <small>CH₄ observations</small>
            </div>

            <div className="gas-card">
              <ArrowUpRight size={22} />
              <span>Carbon equivalent</span>
              <strong>—</strong>
              <small>CO₂e prediction pending</small>
            </div>
          </div>

          <div className="prediction-info">
            <BrainCircuit size={22} />

            <div>
              <strong>AI carbon prediction</strong>

              <p>
                Predictions will use documented measurements,
                suitable datasets and evaluated machine-learning
                models. Preliminary reservoir models are not
                yet validated for Kerala lakes.
              </p>
            </div>
          </div>
        </section>

        <section className="panel">
          <div className="panel-heading">
            <div>
              <span className="eyebrow">MONITORING</span>
              <h2>Water Quality Overview</h2>
            </div>

            <Droplets size={22} />
          </div>

          <div className="empty-state">
            <Droplets size={35} />

            <strong>Water quality monitoring</strong>

            <p>
              {totalWaterSamples > 0
                ? `${totalWaterSamples} water-quality samples are currently recorded.`
                : "Water-quality records will be summarized here."}
            </p>
          </div>
        </section>

      </div>
            <div className="section-grid">
        <section className="panel">
          <div className="panel-header">
            <div>
              <span className="section-label">GEOGRAPHICAL VIEW</span>
              <h2>Kerala Lake Locations</h2>
            </div>
            <button
              className="secondary-button"
              onClick={onOpenMap}
            >
              View Map <ArrowUpRight size={16} />
            </button>
          </div>

          <div className="map-preview">
            <MapPin size={32} />
            <h3>Lake location overview</h3>
            <p>
              {totalLakes > 0
                ? `${totalLakes} registered lake(s) available.`
                : "Register a lake to view its location here."}
            </p>
            <button
              className="primary-button"
              onClick={onOpenMap}
            >
              Open Kerala Lake Map
            </button>
          </div>
        </section>

        <section className="panel">
          <div className="panel-header">
            <div>
              <span className="section-label">PROJECT ACTIVITY</span>
              <h2>Recent Activities</h2>
            </div>
            <Activity size={22} />
          </div>

          <div className="activity-list">
            {totalLakes === 0 &&
            totalWaterSamples === 0 &&
            totalWasteRecords === 0 ? (
              <div className="empty-state">
                <Activity size={28} />
                <h3>No recent activities</h3>
                <p>Project activities will appear here.</p>
              </div>
            ) : (
              <>
                {totalLakes > 0 && (
                  <div className="activity-item">
                    <span className="activity-icon">
                      <Waves size={18} />
                    </span>
                    <div>
                      <strong>Lake records available</strong>
                      <p>{totalLakes} registered lake(s)</p>
                    </div>
                  </div>
                )}

                {totalWaterSamples > 0 && (
                  <div className="activity-item">
                    <span className="activity-icon">
                      <Droplets size={18} />
                    </span>
                    <div>
                      <strong>Water-quality records available</strong>
                      <p>{totalWaterSamples} sample(s) recorded</p>
                    </div>
                  </div>
                )}

                {totalWasteRecords > 0 && (
                  <div className="activity-item">
                    <span className="activity-icon">
                      <Trash2 size={18} />
                    </span>
                    <div>
                      <strong>Waste assessment records available</strong>
                      <p>{totalWasteRecords} assessment(s) recorded</p>
                    </div>
                  </div>
                )}
              </>
            )}
          </div>
        </section>
      </div>
    </>
  );
}

function App() {
  const [activePage, setActivePage] = useState("Dashboard");

  const renderPage = () => {
    switch (activePage) {
      case "Dashboard":
        return (
          <Dashboard
            onAddLake={() => setActivePage("Lake Management")}
            onOpenMap={() => setActivePage("Kerala Lake Map")}
          />
        );

      case "Lake Management":
        return <LakeManagement />;

      case "Kerala Lake Map":
        return <LakeMap />;

      case "Water Quality":
        return <WaterQuality />;

      case "Waste Assessment":
        return <WasteAssessment />;

      case "Carbon Emissions":
        return <CarbonEmissions />;

      default:
        return (
          <div className="placeholder-page">
            <div className="placeholder-icon">
              <Activity size={30} />
            </div>
            <span className="section-label">MODULE UNDER DEVELOPMENT</span>
            <h1>{activePage}</h1>
            <p>
              This module will be available as the EcoLake
              Assessment Platform develops.
            </p>
          </div>
        );
    }
  };

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <Waves size={27} />
          </div>
          <div>
            <h2>EcoLake</h2>
            <span>Assessment Platform</span>
          </div>
        </div>

        <div className="sidebar-section-title">
          MAIN MENU
        </div>

        <nav className="sidebar-nav">
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.name}
                className={`nav-item ${
                  activePage === item.name ? "active" : ""
                }`}
                onClick={() => setActivePage(item.name)}
              >
                <Icon size={19} />
                <span>{item.name}</span>
              </button>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <Settings size={19} />
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumb">
            <Menu size={20} />
            <span>Project</span>
            <span>/</span>
            <strong>{activePage}</strong>
          </div>

          <div className="topbar-actions">
            <div className="search-box">
              <Search size={17} />
              <input
                type="text"
                placeholder="Search..."
              />
            </div>

            <button className="notification-button">
              <Bell size={19} />
            </button>

            <div className="profile-avatar">AJ</div>
          </div>
        </header>

        <div className="content-area">
          {renderPage()}
        </div>

        <footer className="app-footer">
          <span>EcoLake Assessment Platform</span>
          <span>Lake Ecosystem Monitoring & Assessment</span>
        </footer>
      </main>
    </div>
  );
}

export default App;
