
import CsvImport from "./CsvImport";
import { useEffect, useState } from "react";
import {
  Droplets,
  Plus,
  Trash2,
  Save,
  ClipboardList,
  AlertCircle,
  X,
  Upload,
} from "lucide-react";
import "./WaterQuality.css";

const STORAGE_KEY = "ecolake_water_quality";

const emptyForm = {
  lakeId: "",
  sampledAt: new Date().toISOString().slice(0, 10),
  location: "",
  enteredBy: "",
  source: "Manual entry",
  method: "",

  ph: "",
  do: "",
  bod: "",
  cod: "",
  turbidity: "",
  nitrate: "",
  nitrateBasis: "as N",
  phosphate: "",
  phosphateBasis: "as P",
  temperature: "",

  // Optional documented greenhouse-gas flux measurements
  co2Flux: "",
  ch4DiffusiveFlux: "",
  ch4EbullitiveFlux: "",
  n2oFlux: "",
  carbonFluxUnit: "mg C/m²/day",

  notes: "",
};

const parameters = [
  { name: "ph", label: "pH", unit: "pH units", min: 0, max: 14 },
  { name: "do", label: "Dissolved Oxygen", unit: "mg/L", min: 0 },
  { name: "bod", label: "BOD", unit: "mg/L", min: 0 },
  { name: "cod", label: "COD", unit: "mg/L", min: 0 },
  { name: "turbidity", label: "Turbidity", unit: "NTU", min: 0 },
  { name: "nitrate", label: "Nitrate", unit: "mg/L", min: 0 },
  { name: "phosphate", label: "Phosphate", unit: "mg/L", min: 0 },
  { name: "temperature", label: "Temperature", unit: "°C" },
];

const carbonParameters = [
  {
    name: "co2Flux",
    label: "CO₂ Diffusive Flux",
  },
  {
    name: "ch4DiffusiveFlux",
    label: "CH₄ Diffusive Flux",
  },
  {
    name: "ch4EbullitiveFlux",
    label: "CH₄ Ebullitive Flux",
  },
  {
    name: "n2oFlux",
    label: "N₂O Diffusive Flux",
  },
];

function readStorage(key) {
  try {
    const saved = localStorage.getItem(key);
    const parsed = saved ? JSON.parse(saved) : [];
    return Array.isArray(parsed) ? parsed : [];
  } catch (error) {
    console.error("Storage reading error:", error);
    return [];
  }
}

function prepareLakes(records) {
  return records
    .filter((lake) => lake && typeof lake === "object")
    .map((lake, index) => {
      const name = String(
        lake.name ?? lake.lakeName ?? lake.title ?? ""
      ).trim();

      const optionId = String(
        lake.id ?? lake.name ?? lake.lakeName ?? `lake-${index}`
      );

      return {
        ...lake,
        optionId,
        displayName: name || `Registered Lake ${index + 1}`,
      };
    });
}

function WaterQuality() {
  const [lakes, setLakes] = useState(() =>
    prepareLakes(readStorage("ecolake_lakes"))
  );

  const [samples, setSamples] = useState(() =>
    readStorage(STORAGE_KEY)
  );

  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ ...emptyForm });
  const [showCsvImport, setShowCsvImport] = useState(false);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(samples));
    } catch (error) {
      console.error("Unable to save water-quality data:", error);
      window.alert("Unable to save records in browser storage.");
    }
  }, [samples]);

  useEffect(() => {
    const refreshLakes = () => {
      setLakes(prepareLakes(readStorage("ecolake_lakes")));
    };

    window.addEventListener("focus", refreshLakes);
    return () => window.removeEventListener("focus", refreshLakes);
  }, []);

  const openForm = () => {
    const latestLakes = prepareLakes(readStorage("ecolake_lakes"));
    setLakes(latestLakes);
    setForm({ ...emptyForm });
    setShowForm(true);
  };

  const handleChange = (event) => {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const handleSubmit = (event) => {
    event.preventDefault();

    const latestLakes = prepareLakes(readStorage("ecolake_lakes"));
    setLakes(latestLakes);

    if (latestLakes.length === 0) {
      window.alert("Please register a lake first.");
      return;
    }

    const selectedLake = latestLakes.find(
      (lake) => lake.optionId === form.lakeId
    );

    if (!selectedLake) {
      window.alert("Please select a registered lake.");
      return;
    }

    const hasWaterMeasurement = parameters.some(
      (parameter) => form[parameter.name] !== ""
    );

    const hasCarbonMeasurement = carbonParameters.some(
      (parameter) => form[parameter.name] !== ""
    );

    if (!hasWaterMeasurement && !hasCarbonMeasurement) {
      window.alert(
        "Please enter at least one water-quality or carbon-flux measurement."
      );
      return;
    }

    const invalidWaterMeasurement = parameters.find((parameter) => {
      const value = form[parameter.name];

      return (
        value !== "" &&
        (!Number.isFinite(Number(value)) ||
          (parameter.min !== undefined &&
            Number(value) < parameter.min) ||
          (parameter.max !== undefined &&
            Number(value) > parameter.max))
      );
    });

    if (invalidWaterMeasurement) {
      window.alert(
        `Please check the ${invalidWaterMeasurement.label} value.`
      );
      return;
    }

    // Carbon flux values may be negative to represent uptake.
    const invalidCarbonMeasurement = carbonParameters.find((parameter) => {
      const value = form[parameter.name];

      return (
        value !== "" &&
        !Number.isFinite(Number(value))
      );
    });

    if (invalidCarbonMeasurement) {
      window.alert(
        `Please check the ${invalidCarbonMeasurement.label} value.`
      );
      return;
    }

    const newSample = {
      ...form,
      id: Date.now(),
      lakeId: selectedLake.id ?? selectedLake.optionId,
      lakeName: selectedLake.displayName,
      createdAt: new Date().toISOString(),
    };

    setSamples((previous) => [newSample, ...previous]);
    setForm({ ...emptyForm });
    setShowForm(false);

    window.alert("Water-quality sample saved successfully!");
  };

  const handleDelete = (id) => {
    if (window.confirm("Delete this water-quality record?")) {
      setSamples((previous) =>
        previous.filter((sample) => sample.id !== id)
      );
    }
  };

  return (
    <div className="water-quality-page">
      <div className="quality-heading">
        <div>
          <span className="eyebrow">ENVIRONMENTAL DATA</span>
          <h1>Water Quality Monitoring</h1>
          <p>
            Enter and manage manually collected lake water-quality data.
          </p>
        </div>

        <div className="quality-heading-actions">
          <button
            type="button"
            className="csv-open-button"
            onClick={() => setShowCsvImport(true)}
            disabled={lakes.length === 0}
          >
            <Upload size={17} />
            Import CSV
          </button>

          <button
            type="button"
            className="primary-button"
            onClick={openForm}
            disabled={lakes.length === 0}
          >
            <Plus size={17} />
            Add Water Sample
          </button>
        </div>
      </div>

      {showCsvImport && (
        <CsvImport
          lakes={lakes}
          onClose={() => setShowCsvImport(false)}
          onImport={(importedRecords) => {
            setSamples((previous) => [
              ...importedRecords,
              ...previous,
            ]);

            setShowCsvImport(false);

            window.alert(
              `${importedRecords.length} records imported successfully!`
            );
          }}
        />
      )}

      <div className="quality-summary">
        <div className="quality-summary-card">
          <Droplets size={23} />
          <span>Total Samples</span>
          <strong>{samples.length}</strong>
        </div>

        <div className="quality-summary-card">
          <ClipboardList size={23} />
          <span>Registered Lakes</span>
          <strong>{lakes.length}</strong>
        </div>
      </div>

      {lakes.length === 0 && (
        <div className="quality-warning">
          <AlertCircle size={21} />
          <div>
            <strong>No registered lakes found.</strong>
            <p>
              Please register a lake in Lake Management before
              entering measurements.
            </p>
          </div>
        </div>
      )}

      {showForm && (
        <form className="quality-form" onSubmit={handleSubmit}>
          <div className="quality-form-title">
            <div>
              <span className="eyebrow">SAMPLE COLLECTION</span>
              <h2>Enter Water Quality Measurements</h2>
            </div>

            <button
              type="button"
              className="quality-close"
              onClick={() => setShowForm(false)}
              aria-label="Close form"
            >
              <X size={21} />
            </button>
          </div>

          <h3 className="measurement-heading">
            Sampling Information
          </h3>

          <div className="quality-grid">
            <label>
              Select Lake *
              <select
                name="lakeId"
                value={form.lakeId}
                onChange={handleChange}
                required
              >
                <option value="">Select registered lake</option>

                {lakes.map((lake) => (
                  <option
                    key={lake.optionId}
                    value={lake.optionId}
                  >
                    {lake.displayName}
                  </option>
                ))}
              </select>

              <small className="lake-select-help">
                {lakes.length} registered lake(s) available.
              </small>
            </label>

            <label>
              Sampling Date *
              <input
                type="date"
                name="sampledAt"
                value={form.sampledAt}
                onChange={handleChange}
                required
              />
            </label>

            <label>
              Sampling Location *
              <input
                type="text"
                name="location"
                value={form.location}
                onChange={handleChange}
                placeholder="Example: North shore"
                required
              />
            </label>

            <label>
              Entered By *
              <input
                type="text"
                name="enteredBy"
                value={form.enteredBy}
                onChange={handleChange}
                placeholder="Researcher name"
                required
              />
            </label>
          </div>

          <h3 className="measurement-heading">
            Water Quality Parameters
          </h3>

          <p className="quality-help">
            Enter available measurements. Leave unavailable parameters blank.
          </p>

          <div className="quality-grid">
            {parameters.map((parameter) => (
              <label key={parameter.name}>
                {parameter.label} ({parameter.unit})
                <input
                  type="number"
                  step="any"
                  min={parameter.min}
                  max={parameter.max}
                  name={parameter.name}
                  value={form[parameter.name]}
                  onChange={handleChange}
                  placeholder={`Enter ${parameter.label}`}
                />
              </label>
            ))}
          </div>

          <div className="quality-grid basis-grid">
            <label>
              Nitrate Reporting Basis
              <select
                name="nitrateBasis"
                value={form.nitrateBasis}
                onChange={handleChange}
              >
                <option value="as N">As Nitrogen (N)</option>
                <option value="as NO3">As Nitrate (NO₃)</option>
              </select>
            </label>

            <label>
              Phosphate Reporting Basis
              <select
                name="phosphateBasis"
                value={form.phosphateBasis}
                onChange={handleChange}
              >
                <option value="as P">As Phosphorus (P)</option>
                <option value="as PO4">As Phosphate (PO₄)</option>
              </select>
            </label>
          </div>

          <h3 className="measurement-heading">
            Documented Carbon Flux Measurements (Optional)
          </h3>

          <p className="quality-help">
            Enter measured or published flux values only. These values
            are not calculated from water-quality readings. Negative
            values are allowed where the source reports gas uptake.
          </p>

          <div className="quality-grid">
            {carbonParameters.map((parameter) => (
              <label key={parameter.name}>
                {parameter.label}
                <input
                  type="number"
                  step="any"
                  name={parameter.name}
                  value={form[parameter.name]}
                  onChange={handleChange}
                  placeholder="Enter documented flux value"
                />
              </label>
            ))}

            <label>
              Carbon Flux Unit
              <select
                name="carbonFluxUnit"
                value={form.carbonFluxUnit}
                onChange={handleChange}
              >
                <option value="mg C/m²/day">mg C/m²/day</option>
                <option value="µmol gas/m²/day">
                  µmol gas/m²/day
                </option>
              </select>
            </label>
          </div>

          <h3 className="measurement-heading">
            Data Source and Method
          </h3>

          <div className="quality-grid">
            <label>
              Data Source *
              <select
                name="source"
                value={form.source}
                onChange={handleChange}
                required
              >
                <option value="Manual entry">Manual Entry</option>
                <option value="External dataset">External Dataset</option>
                <option value="Published study">Published Study</option>
              </select>
            </label>

            <label>
              Measurement Method *
              <input
                type="text"
                name="method"
                value={form.method}
                onChange={handleChange}
                placeholder="Enter method or reference"
                required
              />
            </label>
          </div>

          <label className="quality-notes">
            Additional Notes
            <textarea
              name="notes"
              value={form.notes}
              onChange={handleChange}
              placeholder="Add observations, carbon measurement method, or data reference..."
              rows={3}
            />
          </label>

          <div className="quality-actions">
            <button
              type="button"
              className="cancel-button"
              onClick={() => setShowForm(false)}
            >
              Cancel
            </button>

            <button type="submit" className="primary-button">
              <Save size={17} />
              Save Measurements
            </button>
          </div>
        </form>
      )}

      <section className="quality-records">
        <div className="quality-records-heading">
          <div>
            <h2>Recorded Water Samples</h2>
            <p>{samples.length} sample(s) recorded</p>
          </div>
          <Droplets size={24} />
        </div>

        {samples.length === 0 ? (
          <div className="quality-empty">
            <Droplets size={38} />
            <h3>No water-quality records yet</h3>
            <p>
              Add manually collected measurements to begin monitoring.
            </p>
          </div>
        ) : (
          <div className="quality-record-list">
            {samples.map((sample) => (
              <article className="quality-record" key={sample.id}>
                <div className="quality-record-top">
                  <div>
                    <h3>{sample.lakeName || "Lake"}</h3>
                    <p>
                      {sample.location} · {sample.sampledAt}
                    </p>
                  </div>

                  <button
                    type="button"
                    className="quality-delete"
                    onClick={() => handleDelete(sample.id)}
                    aria-label="Delete water sample"
                    title="Delete sample"
                  >
                    <Trash2 size={18} />
                  </button>
                </div>

                <div className="measurement-list">
                  {parameters
                    .filter(
                      (parameter) =>
                        sample[parameter.name] !== "" &&
                        sample[parameter.name] !== null &&
                        sample[parameter.name] !== undefined
                    )
                    .map((parameter) => (
                      <div
                        className="measurement-item"
                        key={parameter.name}
                      >
                        <span>{parameter.label}</span>
                        <strong>
                          {sample[parameter.name]} {parameter.unit}
                        </strong>

                        {parameter.name === "nitrate" && (
                          <small>{sample.nitrateBasis}</small>
                        )}

                        {parameter.name === "phosphate" && (
                          <small>{sample.phosphateBasis}</small>
                        )}
                      </div>
                    ))}
                </div>

                {carbonParameters.some(
                  (parameter) =>
                    sample[parameter.name] !== "" &&
                    sample[parameter.name] !== null &&
                    sample[parameter.name] !== undefined
                ) && (
                  <>
                    <h4 className="measurement-heading">
                      Carbon Flux Measurements
                    </h4>

                    <div className="measurement-list">
                      {carbonParameters
                        .filter(
                          (parameter) =>
                            sample[parameter.name] !== "" &&
                            sample[parameter.name] !== null &&
                            sample[parameter.name] !== undefined
                        )
                        .map((parameter) => (
                          <div
                            className="measurement-item"
                            key={parameter.name}
                          >
                            <span>{parameter.label}</span>
                            <strong>
                              {sample[parameter.name]}{" "}
                              {sample.carbonFluxUnit || "Unit not specified"}
                            </strong>
                          </div>
                        ))}
                    </div>
                  </>
                )}

                <div className="quality-record-footer">
                  <span>Source: {sample.source}</span>
                  <span>Method: {sample.method}</span>
                  <span>Entered by: {sample.enteredBy}</span>
                </div>

                {sample.notes && (
                  <p className="record-notes">{sample.notes}</p>
                )}
              </article>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

export default WaterQuality;
