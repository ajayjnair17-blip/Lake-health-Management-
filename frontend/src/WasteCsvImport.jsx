
import { useState } from "react";
import {
  Upload,
  X,
  FileSpreadsheet,
  AlertCircle,
  CheckCircle,
} from "lucide-react";

const requiredHeaders = [
  "lake",
  "assessedat",
  "category",
  "wastetype",
  "quantity",
  "unit",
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
    } else if (
      (char === "\n" || char === "\r") &&
      !insideQuotes
    ) {
      row.push(value.trim());

      if (row.some((cell) => cell !== "")) {
        rows.push(row);
      }

      row = [];
      value = "";

      if (char === "\r" && text[i + 1] === "\n") {
        i++;
      }
    } else {
      value += char;
    }
  }

  row.push(value.trim());

  if (row.some((cell) => cell !== "")) {
    rows.push(row);
  }

  return rows;
}

function normalizeHeader(header) {
  return header.trim().toLowerCase().replace(/[\s_-]+/g, "");
}

function optionalNumber(value) {
  if (value === undefined || value === "") return null;

  const number = Number(value);

  return Number.isFinite(number) ? number : null;
}

function WasteCsvImport({ lakes, onClose, onImport }) {
  const [file, setFile] = useState(null);
  const [records, setRecords] = useState([]);
  const [error, setError] = useState("");
  const [source, setSource] = useState("External dataset");
  const [method, setMethod] = useState("");

  const handleFileChange = (event) => {
    const selectedFile = event.target.files?.[0];

    setError("");
    setFile(null);
    setRecords([]);

    if (!selectedFile) return;

    if (!selectedFile.name.toLowerCase().endsWith(".csv")) {
      setError("Please select a CSV file.");
      return;
    }

    const reader = new FileReader();

    reader.onload = () => {
      try {
        const rows = parseCSV(String(reader.result || ""));

        if (rows.length < 2) {
          setError(
            "CSV must contain a header and at least one data row."
          );
          return;
        }

        const headers = rows[0].map(normalizeHeader);

        const missing = requiredHeaders.filter(
          (header) => !headers.includes(header)
        );

        if (missing.length) {
          setError(
            `Missing required columns: ${missing.join(", ")}.`
          );
          return;
        }

        const parsedRecords = [];
        const allowedCategories = [
          "Solid Waste",
          "Organic Pollution",
        ];

        for (let index = 1; index < rows.length; index++) {
          const cells = rows[index];
          const data = {};

          headers.forEach((header, columnIndex) => {
            data[header] = cells[columnIndex] ?? "";
          });

          const record = {
            lake: data.lake || "",
            assessedAt: data.assessedat || "",
            location: data.location || "",
            category: data.category || "",
            wasteType: data.wastetype || "",
            quantity: data.quantity || "",
            unit: data.unit || "",

            biodegradablePercentage:
              data.biodegradablepercentage || "",

            organicCarbonPercentage:
              data.organiccarbonpercentage || "",

            wasteManagementMethod:
              data.wastemanagementmethod || "Not specified",

            wastewaterFlow: data.wastewaterflow || "",

            wastewaterFlowUnit:
              data.wastewaterflowunit || "m3/day",

            bod: data.bod || "",
            cod: data.cod || "",

            organicTreatmentMethod:
              data.organictreatmentmethod || "Not specified",

            notes: data.notes || "",
            rowNumber: index + 1,
          };

          const category = record.category.trim().toLowerCase();

          if (
            !record.lake.trim() ||
            !record.assessedAt.trim() ||
            !record.wasteType.trim() ||
            !record.unit.trim() ||
            !allowedCategories.some(
              (item) => item.toLowerCase() === category
            )
          ) {
            setError(
              `Please check the lake, date, category, waste type and unit in row ${record.rowNumber}.`
            );
            return;
          }

          if (
            !Number.isFinite(Number(record.quantity)) ||
            Number(record.quantity) <= 0
          ) {
            setError(
              `Invalid quantity in row ${record.rowNumber}.`
            );
            return;
          }

          const percentages = [
            record.biodegradablePercentage,
            record.organicCarbonPercentage,
          ];

          const invalidPercentage = percentages.some(
            (value) =>
              value !== "" &&
              (
                !Number.isFinite(Number(value)) ||
                Number(value) < 0 ||
                Number(value) > 100
              )
          );

          if (invalidPercentage) {
            setError(
              `Invalid percentage in row ${record.rowNumber}. Use values from 0 to 100.`
            );
            return;
          }

          const numericFields = [
            ["wastewaterFlow", "Wastewater flow"],
            ["bod", "BOD"],
            ["cod", "COD"],
          ];

          for (const [field, label] of numericFields) {
            const value = record[field];

            if (
              value !== "" &&
              (
                !Number.isFinite(Number(value)) ||
                Number(value) < 0
              )
            ) {
              setError(
                `Invalid ${label} value in row ${record.rowNumber}.`
              );
              return;
            }
          }

          if (
            record.category === "Organic Pollution" &&
            record.bod !== "" &&
            record.cod !== "" &&
            Number(record.bod) > Number(record.cod)
          ) {
            setError(
              `Please verify BOD and COD in row ${record.rowNumber}.`
            );
            return;
          }

          parsedRecords.push(record);
        }

        if (!parsedRecords.length) {
          setError("No valid data rows found.");
          return;
        }

        setFile(selectedFile);
        setRecords(parsedRecords);

      } catch {
        setError("Unable to read the CSV file.");
      }
    };

    reader.onerror = () => {
      setError("Error reading the selected file.");
    };

    reader.readAsText(selectedFile);
  };

  const handleImport = () => {
    if (!method.trim()) {
      setError(
        "Enter the dataset reference or measurement method."
      );
      return;
    }

    const importedRecords = [];

    for (let index = 0; index < records.length; index++) {
      const record = records[index];

      const selectedLake = lakes.find(
        (lake) =>
          String(lake.name || lake.lakeName || "")
            .trim()
            .toLowerCase() === record.lake.trim().toLowerCase()
      );

      if (!selectedLake) {
        setError(
          `Lake "${record.lake}" in CSV row ${record.rowNumber} is not registered.`
        );
        return;
      }

      importedRecords.push({
        id: `csv-${Date.now()}-${index}`,

        lakeId: selectedLake.id,

        lakeName:
          selectedLake.name || selectedLake.lakeName,

        assessedAt: record.assessedAt,
        location: record.location,

        category: record.category,
        wasteType: record.wasteType,

        quantity: Number(record.quantity),
        unit: record.unit,

        biodegradablePercentage: optionalNumber(
          record.biodegradablePercentage
        ),

        organicCarbonPercentage: optionalNumber(
          record.organicCarbonPercentage
        ),

        wasteManagementMethod:
          record.wasteManagementMethod,

        wastewaterFlow: optionalNumber(
          record.wastewaterFlow
        ),

        wastewaterFlowUnit: record.wastewaterFlowUnit,

        bod: optionalNumber(record.bod),
        cod: optionalNumber(record.cod),

        organicTreatmentMethod:
          record.organicTreatmentMethod,

        source,
        method: method.trim(),
        notes: record.notes,

        createdAt: new Date().toISOString(),
      });
    }

    onImport(importedRecords);
  };

  return (
    <div className="csv-modal-overlay">
      <div className="csv-modal">

        <div className="csv-modal-heading">
          <div>
            <FileSpreadsheet size={25} />
            <h2>Import Waste Assessment CSV</h2>
          </div>

          <button type="button" onClick={onClose}>
            <X size={20} />
          </button>
        </div>

        <p>
          Upload waste and organic pollution observations
          for registered lakes.
        </p>

        <div className="waste-csv-format">
          <strong>Required CSV columns</strong>

          <p>
            lake, assessedAt, category, wasteType, quantity, unit
          </p>

          <small>
            Optional: location, biodegradablePercentage,
            organicCarbonPercentage, wasteManagementMethod,
            wastewaterFlow, wastewaterFlowUnit, bod, cod,
            organicTreatmentMethod, notes.
          </small>
        </div>

        <label className="csv-file-label">
          <Upload size={22} />
          <span>Select CSV file</span>

          <input
            type="file"
            accept=".csv,text/csv"
            onChange={handleFileChange}
          />
        </label>

        {file && (
          <p className="csv-file-name">
            <CheckCircle size={16} />
            {file.name}
          </p>
        )}

        {error && (
          <div className="csv-error">
            <AlertCircle size={18} />
            {error}
          </div>
        )}

        {records.length > 0 && (
          <>
            <div className="waste-csv-fields">

              <label>
                Data Source

                <select
                  value={source}
                  onChange={(event) =>
                    setSource(event.target.value)
                  }
                >
                  <option>External dataset</option>
                  <option>Published study</option>
                  <option>Manual entry</option>
                  <option>Field survey</option>
                </select>
              </label>

              <label>
                Dataset Reference / Method *

                <input
                  value={method}
                  onChange={(event) =>
                    setMethod(event.target.value)
                  }
                  placeholder="Enter dataset or study reference"
                />
              </label>

            </div>

            <h3>Import Preview</h3>

            <p>
              {records.length} record(s) ready for import.
            </p>

            <div className="csv-preview">
              <table>
                <thead>
                  <tr>
                    <th>Lake</th>
                    <th>Date</th>
                    <th>Category</th>
                    <th>Waste Type</th>
                    <th>Quantity</th>
                    <th>Management</th>
                  </tr>
                </thead>

                <tbody>
                  {records.slice(0, 5).map((record) => (
                    <tr key={record.rowNumber}>
                      <td>{record.lake}</td>
                      <td>{record.assessedAt}</td>
                      <td>{record.category}</td>
                      <td>{record.wasteType}</td>

                      <td>
                        {record.quantity} {record.unit}
                      </td>

                      <td>
                        {record.category === "Solid Waste"
                          ? record.wasteManagementMethod
                          : record.organicTreatmentMethod}
                      </td>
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

export default WasteCsvImport;
