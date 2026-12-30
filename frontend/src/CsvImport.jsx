
import { useState } from "react";
import { Upload, X, FileSpreadsheet, AlertCircle } from "lucide-react";
import "./CsvImport.css";

const measurementFields = [
  "ph",
  "do",
  "bod",
  "cod",
  "turbidity",
  "nitrate",
  "phosphate",
  "temperature",
];

function parseCSV(text) {
  const rows = [];
  let row = [];
  let value = "";
  let insideQuotes = false;

  for (let i = 0; i < text.length; i++) {
    const char = text[i];

    if (char === '"' && text[i + 1] === '"') {
      value += '"';
      i++;
    } else if (char === '"') {
      insideQuotes = !insideQuotes;
    } else if (char === "," && !insideQuotes) {
      row.push(value.trim());
      value = "";
    } else if ((char === "\n" || char === "\r") && !insideQuotes) {
      row.push(value.trim());
      if (row.some((cell) => cell !== "")) rows.push(row);
      row = [];
      value = "";
      if (char === "\r" && text[i + 1] === "\n") i++;
    } else {
      value += char;
    }
  }

  row.push(value.trim());
  if (row.some((cell) => cell !== "")) rows.push(row);

  return rows;
}

function normalizeHeader(header) {
  return header.trim().toLowerCase().replace(/[\s_-]+/g, "");
}

function CsvImport({ lakes, onClose, onImport }) {
  const [file, setFile] = useState(null);
  const [records, setRecords] = useState([]);
  const [error, setError] = useState("");
  const [lakeId, setLakeId] = useState("");
  const [enteredBy, setEnteredBy] = useState("");
  const [source, setSource] = useState("External dataset");
  const [method, setMethod] = useState("");

  const handleFileChange = (event) => {
    const selectedFile = event.target.files[0];

    setError("");
    setRecords([]);
    setFile(null);

    if (!selectedFile) return;

    if (!selectedFile.name.toLowerCase().endsWith(".csv")) {
      setError("Please select a CSV file.");
      return;
    }

    const reader = new FileReader();

    reader.onload = () => {
      try {
        const rows = parseCSV(String(reader.result));

        if (rows.length < 2) {
          setError("The CSV file must contain a header and at least one data row.");
          return;
        }

        const headers = rows[0].map(normalizeHeader);

        const requiredHeaders = ["sampledat", "location"];
        const missing = requiredHeaders.filter(
          (header) => !headers.includes(header)
        );

        if (missing.length > 0) {
          setError(
            "Missing required columns: sampledAt and location."
          );
          return;
        }

        const hasMeasurement = measurementFields.some((field) =>
          headers.includes(normalizeHeader(field))
        );

        if (!hasMeasurement) {
          setError("The CSV must contain at least one measurement column.");
          return;
        }

        const parsedRecords = rows.slice(1).map((cells, index) => {
          const record = {};

          headers.forEach((header, columnIndex) => {
            record[header] = cells[columnIndex] ?? "";
          });

          return {
            sampledAt: record.sampledat || "",
            location: record.location || "",
            ph: record.ph || "",
            do: record.do || "",
            bod: record.bod || "",
            cod: record.cod || "",
            turbidity: record.turbidity || "",
            nitrate: record.nitrate || "",
            nitrateBasis: record.nitratebasis || "as N",
            phosphate: record.phosphate || "",
            phosphateBasis: record.phosphatebasis || "as P",
            temperature: record.temperature || "",
            notes: record.notes || "",
            rowNumber: index + 2,
          };
        });

        const invalidRow = parsedRecords.find((record) => {
          if (!record.sampledAt || !record.location) return true;

          return measurementFields.some((field) => {
            const value = record[field];

            if (value === "") return false;

            if (!Number.isFinite(Number(value))) return true;

            if (field === "ph") {
              return Number(value) < 0 || Number(value) > 14;
            }

            if (field !== "temperature") {
              return Number(value) < 0;
            }

            return false;
          });
        });

        if (invalidRow) {
          setError(
            `Please check the date, location or measurement values in CSV row ${invalidRow.rowNumber}.`
          );
          return;
        }

        setFile(selectedFile);
        setRecords(parsedRecords);
      } catch (err) {
        setError("Unable to read this CSV file.");
      }
    };

    reader.onerror = () => {
      setError("Error reading the selected file.");
    };

    reader.readAsText(selectedFile);
  };

  const handleImport = () => {
    const selectedLake = lakes.find(
      (lake) => lake.optionId === lakeId
    );

    if (!selectedLake) {
      setError("Please select a registered lake.");
      return;
    }

    if (!enteredBy.trim() || !method.trim()) {
      setError("Please enter the researcher name and data method/reference.");
      return;
    }

    const importedRecords = records.map((record, index) => {
      const { rowNumber, ...data } = record;

      return {
        ...data,
        id: Date.now() + index,
        lakeId: selectedLake.id ?? selectedLake.optionId,
        lakeName: selectedLake.displayName,
        enteredBy: enteredBy.trim(),
        source,
        method: method.trim(),
        createdAt: new Date().toISOString(),
      };
    });

    onImport(importedRecords);
  };

  return (
    <div className="csv-modal-overlay">
      <div className="csv-modal">
        <div className="csv-modal-heading">
          <div>
            <FileSpreadsheet size={25} />
            <h2>Import Water Quality CSV</h2>
          </div>

          <button type="button" onClick={onClose}>
            <X size={20} />
          </button>
        </div>

        <p>
          Upload a CSV containing water-quality observations.
        </p>

        <label className="csv-file-label">
          <Upload size={22} />
          <span>Select CSV file</span>
          <input
            type="file"
            accept=".csv,text/csv"
            onChange={handleFileChange}
          />
        </label>

        {file && <p className="csv-file-name">{file.name}</p>}

        {error && (
          <div className="csv-error">
            <AlertCircle size={18} />
            {error}
          </div>
        )}

        {records.length > 0 && (
          <>
            <div className="csv-grid">
              <label>
                Registered Lake *
                <select
                  value={lakeId}
                  onChange={(event) => setLakeId(event.target.value)}
                >
                  <option value="">Select lake</option>
                  {lakes.map((lake) => (
                    <option key={lake.optionId} value={lake.optionId}>
                      {lake.displayName}
                    </option>
                  ))}
                </select>
              </label>

              <label>
                Entered By *
                <input
                  value={enteredBy}
                  onChange={(event) => setEnteredBy(event.target.value)}
                  placeholder="Researcher name"
                />
              </label>

              <label>
                Data Source *
                <select
                  value={source}
                  onChange={(event) => setSource(event.target.value)}
                >
                  <option value="External dataset">External Dataset</option>
                  <option value="Published study">Published Study</option>
                  <option value="Manual entry">Manual Entry</option>
                </select>
              </label>

              <label>
                Method / Dataset Reference *
                <input
                  value={method}
                  onChange={(event) => setMethod(event.target.value)}
                  placeholder="Enter source or method"
                />
              </label>
            </div>

            <h3>Import Preview</h3>
            <p>{records.length} record(s) ready for import.</p>

            <div className="csv-preview">
              <table>
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>Location</th>
                    <th>pH</th>
                    <th>DO</th>
                    <th>BOD</th>
                  </tr>
                </thead>
                <tbody>
                  {records.slice(0, 5).map((record) => (
                    <tr key={record.rowNumber}>
                      <td>{record.sampledAt}</td>
                      <td>{record.location}</td>
                      <td>{record.ph || "-"}</td>
                      <td>{record.do || "-"}</td>
                      <td>{record.bod || "-"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}

        <div className="csv-actions">
          <button type="button" onClick={onClose}>
            Cancel
          </button>

          <button
            type="button"
            onClick={handleImport}
            disabled={records.length === 0}
          >
            <Upload size={16} />
            Import Records
          </button>
        </div>
      </div>
    </div>
  );
}

export default CsvImport;
