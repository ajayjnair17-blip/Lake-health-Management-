import { useEffect, useState } from "react";
import {
  Trash2,
  Plus,
  ClipboardList,
  Leaf,
  Droplets,
  Save,
  X,
  AlertCircle,
  Upload,
  Pencil,
} from "lucide-react";

import WasteCsvImport from "./WasteCsvImport";
import "./WasteAssessment.css";

const STORAGE_KEY = "ecolake_waste_assessments";

const wasteTypes = {
  "Solid Waste": [
    "Food waste",
    "Leaves and plant residues",
    "Dead aquatic plants",
    "Plastic",
    "Paper and cardboard",
    "Cloth and textile",
    "Agricultural residues",
    "Other solid waste",
  ],
  "Organic Pollution": [
    "Domestic sewage",
    "Untreated wastewater",
    "Organic industrial discharge",
    "Animal waste",
    "Food-processing wastewater",
    "Agricultural runoff",
    "Other organic pollution",
  ],
};

const emptyForm = {
  lakeId: "",
  assessedAt: new Date().toISOString().slice(0, 10),
  location: "",
  category: "Solid Waste",
  wasteType: "Food waste",
  quantity: "",
  unit: "kg/day",

  biodegradablePercentage: "",
  organicCarbonPercentage: "",

  wasteManagementMethod: "Not specified",

  wastewaterFlow: "",
  wastewaterFlowUnit: "m3/day",
  bod: "",
  cod: "",
  organicTreatmentMethod: "Not specified",

  source: "Manual entry",
  method: "",
  notes: "",
};

function readStorage(key) {
  try {
    const data = JSON.parse(localStorage.getItem(key) || "[]");
    return Array.isArray(data) ? data : [];
  } catch {
    return [];
  }
}

function optionalNumber(value) {
  return value === "" ? null : Number(value);
}

function WasteAssessment() {
  const [lakes, setLakes] = useState(() =>
    readStorage("ecolake_lakes")
  );

  const [records, setRecords] = useState(() =>
    readStorage(STORAGE_KEY)
  );

  const [showForm, setShowForm] = useState(false);
  const [showCsvImport, setShowCsvImport] = useState(false);
  const [editingId, setEditingId] = useState(null);

  const [form, setForm] = useState({ ...emptyForm });
  const [message, setMessage] = useState("");

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(records));
  }, [records]);

  useEffect(() => {
    const refreshData = () => {
      setLakes(readStorage("ecolake_lakes"));
    };

    window.addEventListener("focus", refreshData);
    window.addEventListener("storage", refreshData);

    return () => {
      window.removeEventListener("focus", refreshData);
      window.removeEventListener("storage", refreshData);
    };
  }, []);

  const updateForm = (field, value) => {
    setForm((previous) => ({
      ...previous,
      [field]: value,
    }));
  };

  const handleCategoryChange = (category) => {
    setForm((previous) => ({
      ...previous,
      category,
      wasteType: wasteTypes[category][0],
      quantity: "",
      unit:
        category === "Solid Waste" ? "kg/day" : "L/day",
    }));
  };

  const validateOptionalNumber = (value, label, min = 0) => {
    if (value === "") return "";

    const number = Number(value);

    if (!Number.isFinite(number) || number < min) {
      return `${label} must be a valid number greater than or equal to ${min}.`;
    }

    return "";
  };

  const handleSubmit = (event) => {
    event.preventDefault();
    setMessage("");

    if (!form.lakeId) {
      setMessage("Please select a lake.");
      return;
    }

    if (
      form.quantity === "" ||
      !Number.isFinite(Number(form.quantity)) ||
      Number(form.quantity) <= 0
    ) {
      setMessage("Enter a valid quantity greater than zero.");
      return;
    }

    const selectedLake = lakes.find(
      (lake) => String(lake.id) === String(form.lakeId)
    );

    if (!selectedLake) {
      setMessage("The selected lake could not be found.");
      return;
    }

    for (const [value, label] of [
      [form.biodegradablePercentage, "Biodegradable percentage"],
      [form.organicCarbonPercentage, "Organic carbon percentage"],
    ]) {
      if (
        value !== "" &&
        (
          !Number.isFinite(Number(value)) ||
          Number(value) < 0 ||
          Number(value) > 100
        )
      ) {
        setMessage(`${label} must be between 0 and 100.`);
        return;
      }
    }

    const optionalFields = [
      [form.wastewaterFlow, "Wastewater flow"],
      [form.bod, "BOD"],
      [form.cod, "COD"],
    ];

    for (const [value, label] of optionalFields) {
      const error = validateOptionalNumber(value, label);

      if (error) {
        setMessage(error);
        return;
      }
    }

    if (
      form.category === "Organic Pollution" &&
      form.wastewaterFlow !== "" &&
      Number(form.wastewaterFlow) <= 0
    ) {
      setMessage("Wastewater flow must be greater than zero.");
      return;
    }

    if (
      form.category === "Organic Pollution" &&
      form.bod !== "" &&
      form.cod !== "" &&
      Number(form.bod) > Number(form.cod)
    ) {
      setMessage(
        "Please verify the BOD and COD values. BOD is normally not greater than COD."
      );
      return;
    }

    const updatedRecord = {
      ...form,

      id: editingId || `${Date.now()}-${Math.random()
        .toString(36)
        .slice(2, 8)}`,

      lakeName:
        selectedLake.name ||
        selectedLake.lakeName ||
        "Unknown lake",

      quantity: Number(form.quantity),

      biodegradablePercentage: optionalNumber(
        form.biodegradablePercentage
      ),

      organicCarbonPercentage: optionalNumber(
        form.organicCarbonPercentage
      ),

      wastewaterFlow: optionalNumber(form.wastewaterFlow),
      bod: optionalNumber(form.bod),
      cod: optionalNumber(form.cod),

      createdAt:
        editingId
          ? records.find((record) => record.id === editingId)?.createdAt ||
            new Date().toISOString()
          : new Date().toISOString(),

      updatedAt: editingId ? new Date().toISOString() : undefined,
    };

    if (editingId) {
      setRecords((previous) =>
        previous.map((record) =>
          record.id === editingId ? updatedRecord : record
        )
      );

      setMessage("Waste assessment updated successfully.");
    } else {
      setRecords((previous) => [updatedRecord, ...previous]);

      setMessage("Waste assessment saved successfully.");
    }

    setForm({ ...emptyForm });
    setEditingId(null);
    setShowForm(false);
  };

  const handleCsvImport = (importedRecords) => {
    setRecords((previous) => [
      ...importedRecords,
      ...previous,
    ]);

    setShowCsvImport(false);

    setMessage(
      `${importedRecords.length} waste record(s) imported successfully.`
    );
  };

  const editRecord = (record) => {
    setMessage("");
    setEditingId(record.id);

    setForm({
      ...emptyForm,
      ...record,
      lakeId: String(record.lakeId ?? ""),
      quantity: record.quantity ?? "",
      biodegradablePercentage:
        record.biodegradablePercentage ?? "",
      organicCarbonPercentage:
        record.organicCarbonPercentage ?? "",
      wastewaterFlow: record.wastewaterFlow ?? "",
      bod: record.bod ?? "",
      cod: record.cod ?? "",
    });

    setShowCsvImport(false);
    setShowForm(true);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const cancelForm = () => {
    setShowForm(false);
    setEditingId(null);
    setForm({ ...emptyForm });
    setMessage("");
  };

  const deleteRecord = (id) => {
    if (window.confirm("Delete this waste assessment record?")) {
      setRecords((previous) =>
        previous.filter((record) => record.id !== id)
      );

      setMessage("Waste assessment deleted.");
    }
  };

  const solidCount = records.filter(
    (record) => record.category === "Solid Waste"
  ).length;

  const organicCount = records.filter(
    (record) => record.category === "Organic Pollution"
  ).length;
   return (
    <div className="waste-page">

      {/* Page Heading */}
      <div className="waste-heading">
        <div>
          <span className="waste-eyebrow">
            ECOSYSTEM MONITORING
          </span>

          <h1>Waste Assessment</h1>

          <p>
            Record solid waste and organic pollution observed in
            registered lakes.
          </p>
        </div>

        <div className="waste-heading-actions">
          <button
            className="waste-secondary-button"
            onClick={() => {
              setMessage("");
              setShowCsvImport(true);
            }}
            disabled={lakes.length === 0}
          >
            <Upload size={17} />
            Import CSV
          </button>

          <button
            className="waste-primary-button"
            onClick={() => {
              setMessage("");
              setEditingId(null);
              setForm({ ...emptyForm });
              setShowForm(true);
            }}
            disabled={lakes.length === 0}
          >
            <Plus size={18} />
            Add Waste Record
          </button>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="waste-summary-grid">

        <div className="waste-summary-card">
          <div className="waste-summary-icon">
            <ClipboardList size={22} />
          </div>

          <span>Total Assessments</span>
          <strong>{records.length}</strong>
          <small>Saved records</small>
        </div>

        <div className="waste-summary-card">
          <div className="waste-summary-icon solid-icon">
            <Trash2 size={22} />
          </div>

          <span>Solid Waste Records</span>
          <strong>{solidCount}</strong>
          <small>Solid waste observations</small>
        </div>

        <div className="waste-summary-card">
          <div className="waste-summary-icon organic-icon">
            <Droplets size={22} />
          </div>

          <span>Organic Pollution Records</span>
          <strong>{organicCount}</strong>
          <small>Organic pollution observations</small>
        </div>

        <div className="waste-summary-card">
          <div className="waste-summary-icon lake-icon">
            <Leaf size={22} />
          </div>

          <span>Registered Lakes</span>
          <strong>{lakes.length}</strong>
          <small>Available for assessment</small>
        </div>

      </div>

      {/* Lake Warning */}
      {lakes.length === 0 && (
        <div className="waste-notice">
          <AlertCircle size={20} />

          <div>
            <strong>No registered lakes found</strong>

            <p>
              Register a lake in Lake Management before adding
              waste assessment records.
            </p>
          </div>
        </div>
      )}

      {/* Messages */}
      {message && (
        <div className="waste-message">
          {message}
        </div>
      )}

      {/* Add / Edit Form */}
      {showForm && (
        <section className="waste-form-panel">

          <div className="waste-form-heading">
            <div>
              <h2>
                {editingId
                  ? "Edit Waste Assessment"
                  : "New Waste Assessment"}
              </h2>

              <p>
                Enter observed waste and pollution information.
              </p>
            </div>

            <button
              className="waste-close-button"
              onClick={cancelForm}
              aria-label="Close form"
            >
              <X size={20} />
            </button>
          </div>

          <form onSubmit={handleSubmit}>

            <div className="waste-form-grid">

              {/* Lake */}
              <div className="waste-field">
                <label>Select Lake *</label>

                <select
                  value={form.lakeId}
                  onChange={(event) =>
                    updateForm("lakeId", event.target.value)
                  }
                  required
                >
                  <option value="">
                    Choose a registered lake
                  </option>

                  {lakes.map((lake) => (
                    <option
                      key={lake.id}
                      value={String(lake.id)}
                    >
                      {lake.name || lake.lakeName || "Unnamed lake"}
                    </option>
                  ))}
                </select>
              </div>

              {/* Assessment Date */}
              <div className="waste-field">
                <label>Assessment Date *</label>

                <input
                  type="date"
                  value={form.assessedAt}
                  onChange={(event) =>
                    updateForm("assessedAt", event.target.value)
                  }
                  required
                />
              </div>

              {/* Location */}
              <div className="waste-field">
                <label>Assessment Location</label>

                <input
                  type="text"
                  value={form.location}
                  onChange={(event) =>
                    updateForm("location", event.target.value)
                  }
                  placeholder="e.g. Northern bank"
                />
              </div>

              {/* Category */}
              <div className="waste-field">
                <label>Waste Category *</label>

                <select
                  value={form.category}
                  onChange={(event) =>
                    handleCategoryChange(event.target.value)
                  }
                >
                  <option>Solid Waste</option>
                  <option>Organic Pollution</option>
                </select>
              </div>

              {/* Waste Type */}
              <div className="waste-field">
                <label>Waste Type *</label>

                <select
                  value={form.wasteType}
                  onChange={(event) =>
                    updateForm("wasteType", event.target.value)
                  }
                >
                  {wasteTypes[form.category].map((type) => (
                    <option key={type} value={type}>
                      {type}
                    </option>
                  ))}
                </select>
              </div>

              {/* Quantity */}
              <div className="waste-field">
                <label>
                  {form.category === "Solid Waste"
                    ? "Waste Quantity *"
                    : "Pollution Quantity *"}
                </label>

                <input
                  type="number"
                  min="0.001"
                  step="any"
                  value={form.quantity}
                  onChange={(event) =>
                    updateForm("quantity", event.target.value)
                  }
                  placeholder="Enter quantity"
                  required
                />
              </div>

              {/* Unit */}
              <div className="waste-field">
                <label>Measurement Unit *</label>

                <select
                  value={form.unit}
                  onChange={(event) =>
                    updateForm("unit", event.target.value)
                  }
                >
                  <option value="kg/day">kg/day</option>
                  <option value="kg/survey">kg/survey</option>
                  <option value="tonnes/day">tonnes/day</option>
                  <option value="L/day">L/day</option>
                  <option value="m³/day">m³/day</option>
                  <option value="mg/L">mg/L</option>
                </select>
              </div>

              {/* Solid Waste Fields */}
              {form.category === "Solid Waste" && (
                <>
                  <div className="waste-field">
                    <label>Biodegradable Percentage (%)</label>

                    <input
                      type="number"
                      min="0"
                      max="100"
                      step="any"
                      value={form.biodegradablePercentage}
                      onChange={(event) =>
                        updateForm(
                          "biodegradablePercentage",
                          event.target.value
                        )
                      }
                      placeholder="Enter percentage"
                    />
                  </div>

                  <div className="waste-field">
                    <label>Organic Carbon Percentage (%)</label>

                    <input
                      type="number"
                      min="0"
                      max="100"
                      step="any"
                      value={form.organicCarbonPercentage}
                      onChange={(event) =>
                        updateForm(
                          "organicCarbonPercentage",
                          event.target.value
                        )
                      }
                      placeholder="Optional"
                    />
                  </div>

                  <div className="waste-field full-width">
                    <label>
                      Waste Management / Disposal Method
                    </label>

                    <select
                      value={form.wasteManagementMethod}
                      onChange={(event) =>
                        updateForm(
                          "wasteManagementMethod",
                          event.target.value
                        )
                      }
                    >
                      <option>Not specified</option>
                      <option>Open dumping</option>
                      <option>Sanitary landfill</option>
                      <option>Composting</option>
                      <option>Anaerobic digestion</option>
                      <option>Recycling</option>
                      <option>Incineration</option>
                      <option>Open burning</option>
                      <option>Other</option>
                    </select>
                  </div>
                </>
              )}

              {/* Organic Pollution Fields */}
              {form.category === "Organic Pollution" && (
                <>
                  <div className="waste-field full-width">
                    <label>
                      Wastewater Treatment / Discharge Method
                    </label>

                    <select
                      value={form.organicTreatmentMethod}
                      onChange={(event) =>
                        updateForm(
                          "organicTreatmentMethod",
                          event.target.value
                        )
                      }
                    >
                      <option>Not specified</option>
                      <option>Direct discharge into lake</option>
                      <option>Untreated discharge</option>
                      <option>Septic tank</option>
                      <option>Primary treatment</option>
                      <option>Secondary treatment</option>
                      <option>Advanced treatment</option>
                      <option>Anaerobic treatment</option>
                      <option>Constructed wetland</option>
                      <option>Other</option>
                    </select>
                  </div>

                  <div className="waste-field">
                    <label>Wastewater Flow Rate</label>

                    <input
                      type="number"
                      min="0"
                      step="any"
                      value={form.wastewaterFlow}
                      onChange={(event) =>
                        updateForm(
                          "wastewaterFlow",
                          event.target.value
                        )
                      }
                      placeholder="Optional"
                    />
                  </div>

                  <div className="waste-field">
                    <label>Flow Rate Unit</label>

                    <select
                      value={form.wastewaterFlowUnit}
                      onChange={(event) =>
                        updateForm(
                          "wastewaterFlowUnit",
                          event.target.value
                        )
                      }
                    >
                      <option value="m3/day">m³/day</option>
                      <option value="L/day">L/day</option>
                    </select>
                  </div>

                  <div className="waste-field">
                    <label>BOD (mg/L)</label>

                    <input
                      type="number"
                      min="0"
                      step="any"
                      value={form.bod}
                      onChange={(event) =>
                        updateForm("bod", event.target.value)
                      }
                      placeholder="Optional"
                    />
                  </div>

                  <div className="waste-field">
                    <label>COD (mg/L)</label>

                    <input
                      type="number"
                      min="0"
                      step="any"
                      value={form.cod}
                      onChange={(event) =>
                        updateForm("cod", event.target.value)
                      }
                      placeholder="Optional"
                    />
                  </div>
                </>
              )}

              {/* Data Source */}
              <div className="waste-field">
                <label>Data Source</label>

                <select
                  value={form.source}
                  onChange={(event) =>
                    updateForm("source", event.target.value)
                  }
                >
                  <option>Manual entry</option>
                  <option>External dataset</option>
                  <option>Published study</option>
                  <option>Field survey</option>
                </select>
              </div>

              {/* Measurement Method */}
              <div className="waste-field">
                <label>Measurement Method</label>

                <input
                  type="text"
                  value={form.method}
                  onChange={(event) =>
                    updateForm("method", event.target.value)
                  }
                  placeholder="e.g. Weighing or laboratory analysis"
                />
              </div>

              {/* Notes */}
              <div className="waste-field full-width">
                <label>Additional Notes / Reference</label>

                <textarea
                  rows="3"
                  value={form.notes}
                  onChange={(event) =>
                    updateForm("notes", event.target.value)
                  }
                  placeholder="Enter observations, study references or measurement details..."
                />
              </div>

            </div>

            <div className="waste-form-actions">

              <button
                type="button"
                className="waste-cancel-button"
                onClick={cancelForm}
              >
                Cancel
              </button>

              <button
                type="submit"
                className="waste-primary-button"
              >
                <Save size={17} />
                {editingId ? "Update Assessment" : "Save Assessment"}
              </button>

            </div>

          </form>
        </section>
      )}
       {/* Waste Assessment Records */}
      <section className="waste-records-panel">

        <div className="waste-records-heading">
          <div>
            <h2>Waste Assessment Records</h2>
            <p>Previously saved observations</p>
          </div>

          <span>{records.length} Records</span>
        </div>

        {records.length === 0 ? (
          <div className="waste-empty-state">
            <Trash2 size={38} />

            <strong>No waste assessments yet</strong>

            <p>
              Add a waste assessment to see its details here.
            </p>
          </div>
        ) : (
          <div className="waste-table-wrapper">

            <table className="waste-table">

              <thead>
                <tr>
                  <th>Lake</th>
                  <th>Date</th>
                  <th>Category</th>
                  <th>Waste Type</th>
                  <th>Quantity</th>
                  <th>Management Method</th>
                  <th>Action</th>
                </tr>
              </thead>

              <tbody>
                {records.map((record) => (
                  <tr key={record.id}>

                    <td>{record.lakeName}</td>

                    <td>{record.assessedAt}</td>

                    <td>
                      <span className="waste-category-tag">
                        {record.category}
                      </span>
                    </td>

                    <td>{record.wasteType}</td>

                    <td>
                      {record.quantity} {record.unit}
                    </td>

                    <td>
                      {record.category === "Solid Waste"
                        ? record.wasteManagementMethod ||
                          "Not specified"
                        : record.organicTreatmentMethod ||
                          "Not specified"}
                    </td>

                    <td>
                      <div className="waste-action-buttons">

                        {/* Edit Button */}
                        <button
                          type="button"
                          className="waste-edit-button"
                          onClick={() => editRecord(record)}
                          aria-label="Edit record"
                          title="Edit record"
                        >
                          <Pencil size={17} />
                        </button>

                        {/* Delete Button */}
                        <button
                          type="button"
                          className="waste-delete-button"
                          onClick={() => deleteRecord(record.id)}
                          aria-label="Delete record"
                          title="Delete record"
                        >
                          <Trash2 size={17} />
                        </button>

                      </div>
                    </td>

                  </tr>
                ))}
              </tbody>

            </table>

          </div>
        )}

      </section>

      {/* CSV Import */}
      {showCsvImport && (
        <WasteCsvImport
          lakes={lakes}
          onClose={() => setShowCsvImport(false)}
          onImport={handleCsvImport}
        />
      )}

    </div>
  );
}

export default WasteAssessment;      