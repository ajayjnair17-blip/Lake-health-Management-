
import { useEffect, useState } from "react";
import {
  Plus,
  Waves,
  Trash2,
  MapPin,
  Pencil,
  X,
  Eye,
  Save,
} from "lucide-react";
import "./LakeManagement.css";

// Initial empty registration form
const emptyForm = {
  name: "",
  district: "",
  state: "",
  latitude: "",
  longitude: "",
  area: "",
  depth: "",
  description: "",
};

function LakeManagement() {
  // Store registered lakes temporarily
// Load registered lakes from browser storage
const [lakes, setLakes] = useState(() => {
  try {
    const savedLakes = localStorage.getItem("ecolake_lakes");
    return savedLakes ? JSON.parse(savedLakes) : [];
  } catch (error) {
    console.error("Unable to load lakes:", error);
    return [];
  }
});

// Save lakes whenever the list changes
useEffect(() => {
  try {
    localStorage.setItem(
      "ecolake_lakes",
      JSON.stringify(lakes)
    );
  } catch (error) {
    console.error("Unable to save lakes:", error);
  }
}, [lakes]);

  // Control registration form visibility
  const [showForm, setShowForm] = useState(false);

  // Track the lake being edited
  const [editingId, setEditingId] = useState(null);

  // Store form information
  const [form, setForm] = useState({ ...emptyForm });

  // Track the lake selected for viewing
  const [selectedLake, setSelectedLake] = useState(null);

  // Update form fields
  const handleChange = (event) => {
    const { name, value } = event.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  // Open a new registration form
  const openAddForm = () => {
    setForm({ ...emptyForm });
    setEditingId(null);
    setShowForm(true);
    setSelectedLake(null);
  };

  // Close the registration form
  const closeForm = () => {
    setShowForm(false);
    setEditingId(null);
    setForm({ ...emptyForm });
  };

  // Save or update lake information
  const handleSubmit = (event) => {
    event.preventDefault();

    const lakeData = {
      ...form,
      id: editingId !== null ? editingId : Date.now(),
    };

    if (editingId !== null) {
      setLakes((previous) =>
        previous.map((lake) =>
          lake.id === editingId ? lakeData : lake
        )
      );
    } else {
      setLakes((previous) => [...previous, lakeData]);
    }

    closeForm();
  };

  // Edit an existing lake
  const handleEdit = (lake) => {
    setForm({
      name: lake.name,
      district: lake.district,
      state: lake.state,
      latitude: lake.latitude,
      longitude: lake.longitude,
      area: lake.area,
      depth: lake.depth,
      description: lake.description,
    });

    setEditingId(lake.id);
    setSelectedLake(null);
    setShowForm(true);
  };

  // Delete a lake
  const handleDelete = (id) => {
    const confirmed = window.confirm(
      "Are you sure you want to delete this lake?"
    );

    if (confirmed) {
      setLakes((previous) =>
        previous.filter((lake) => lake.id !== id)
      );

      if (selectedLake?.id === id) {
        setSelectedLake(null);
      }
    }
  };

  // View complete lake information
  const handleView = (lake) => {
    setSelectedLake(lake);
    setShowForm(false);
  };

  return (
    <div className="lake-management">

      {/* PAGE HEADER */}

      <div className="lake-heading">
        <div>
          <span className="eyebrow">LAKE DATABASE</span>
          <h1>Lake Management</h1>
          <p>
            Register, manage and monitor your lakes.
          </p>
        </div>

        <button
          type="button"
          className="primary-button"
          onClick={openAddForm}
        >
          <Plus size={17} />
          Add New Lake
        </button>
      </div>

      {/* REGISTRATION FORM */}

      {showForm && (
        <form
          className="lake-form"
          onSubmit={handleSubmit}
        >
          <div className="form-title">
            <div>
              <span className="eyebrow">
                LAKE INFORMATION
              </span>

              <h2>
                {editingId !== null
                  ? "Edit Lake Details"
                  : "Register New Lake"}
              </h2>
            </div>

            <button
              type="button"
              onClick={closeForm}
              aria-label="Close form"
            >
              <X size={21} />
            </button>
          </div>

          <div className="lake-form-grid">

            <label>
              Lake Name *
              <input
                type="text"
                name="name"
                value={form.name}
                onChange={handleChange}
                placeholder="Enter lake name"
                required
              />
            </label>

            <label>
              District *
              <input
                type="text"
                name="district"
                value={form.district}
                onChange={handleChange}
                placeholder="Enter district"
                required
              />
            </label>

            <label>
              State *
              <input
                type="text"
                name="state"
                value={form.state}
                onChange={handleChange}
                placeholder="Enter state"
                required
              />
            </label>

            <label>
              Latitude
              <input
                type="number"
                name="latitude"
                value={form.latitude}
                onChange={handleChange}
                placeholder="Enter latitude"
                min="-90"
                max="90"
                step="any"
              />
            </label>

            <label>
              Longitude
              <input
                type="number"
                name="longitude"
                value={form.longitude}
                onChange={handleChange}
                placeholder="Enter longitude"
                min="-180"
                max="180"
                step="any"
              />
            </label>

            <label>
              Lake Area (hectares)
              <input
                type="number"
                name="area"
                value={form.area}
                onChange={handleChange}
                placeholder="Enter lake area"
                min="0"
                step="any"
              />
            </label>

            <label>
              Mean Depth (metres)
              <input
                type="number"
                name="depth"
                value={form.depth}
                onChange={handleChange}
                placeholder="Enter mean depth"
                min="0"
                step="any"
              />
            </label>

          </div>

          <label className="description-field">
            Description
            <textarea
              name="description"
              value={form.description}
              onChange={handleChange}
              placeholder="Enter lake description..."
              rows={4}
            />
          </label>

          <div className="lake-form-actions">

            <button
              type="button"
              className="cancel-button"
              onClick={closeForm}
            >
              Cancel
            </button>

            <button
              type="submit"
              className="primary-button"
            >
              <Save size={17} />

              {editingId !== null
                ? "Update Lake"
                : "Save Lake"}
            </button>

          </div>
        </form>
      )}

      {/* SELECTED LAKE DETAILS */}

      {selectedLake && (
        <div className="lake-form">
          <div className="form-title">
            <h2>Lake Details</h2>

            <button
              type="button"
              onClick={() => setSelectedLake(null)}
              aria-label="Close lake details"
            >
              <X size={21} />
            </button>
          </div>

          <h3>{selectedLake.name}</h3>

          <p>
            District: {selectedLake.district}
          </p>

          <p>
            State: {selectedLake.state}
          </p>

          <p>
            Latitude: {selectedLake.latitude || "Not recorded"}
          </p>

          <p>
            Longitude: {selectedLake.longitude || "Not recorded"}
          </p>

          <p>
            Area: {selectedLake.area || "Not recorded"} hectares
          </p>

          <p>
            Mean Depth: {selectedLake.depth || "Not recorded"} metres
          </p>

          <p>
            Description: {selectedLake.description || "Not provided"}
          </p>
        </div>
      )}

      {/* REGISTERED LAKES */}

      <div className="lake-list">

        <div className="lake-list-heading">
          <div>
            <h2>Registered Lakes</h2>

            <p>
              {lakes.length} lake(s) registered
            </p>
          </div>

          <Waves size={25} />
        </div>

        {lakes.length === 0 ? (

          <div className="lake-empty">
            <MapPin size={40} />

            <h3>No lakes registered yet</h3>

            <p>
              Click Add New Lake to register your first lake.
            </p>

            <button
              type="button"
              className="primary-button"
              onClick={openAddForm}
            >
              <Plus size={17} />
              Register First Lake
            </button>
          </div>

        ) : (

          <div className="lake-cards">

            {lakes.map((lake) => (

              <div className="lake-card" key={lake.id}>

                <div className="lake-card-top">
                  <Waves size={25} />

                  <div className="lake-actions">

                    <button
                      type="button"
                      onClick={() => handleView(lake)}
                      aria-label={`View ${lake.name}`}
                      title="View lake"
                    >
                      <Eye size={17} />
                    </button>

                    <button
                      type="button"
                      onClick={() => handleEdit(lake)}
                      aria-label={`Edit ${lake.name}`}
                      title="Edit lake"
                    >
                      <Pencil size={17} />
                    </button>

                    <button
                      type="button"
                      onClick={() => handleDelete(lake.id)}
                      aria-label={`Delete ${lake.name}`}
                      title="Delete lake"
                    >
                      <Trash2 size={17} />
                    </button>

                  </div>
                </div>

                <h3>{lake.name}</h3>

                <p>
                  {lake.district}, {lake.state}
                </p>

                <div className="lake-details">

                  <span>
                    Area: {lake.area || "Not recorded"} ha
                  </span>

                  <span>
                    Depth: {lake.depth || "Not recorded"} m
                  </span>

                </div>

                <small>
                  Coordinates:{" "}
                  {lake.latitude || "—"},{" "}
                  {lake.longitude || "—"}
                </small>

              </div>

            ))}

          </div>

        )}

      </div>

    </div>
  );
}

export default LakeManagement;
