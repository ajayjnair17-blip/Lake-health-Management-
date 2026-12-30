import { useEffect, useMemo, useState } from "react";
import {
  Cloud,
  Activity,
  Leaf,
  Database,
  CheckCircle2,
  Waves,
  MapPin,
  Recycle,
  Trash2,
  Droplets,
} from "lucide-react";

import "./CarbonEmissions.css";

const LAKES_KEY = "ecolake_lakes";
const WATER_KEY = "ecolake_water_quality";
const WASTE_KEY = "ecolake_waste_assessments";

// IPCC 2019 Refinement, Volume 5, Table 6.3.
const DOMESTIC_WASTEWATER_EF = 0.114;

// IPCC 2006 Guidelines, Volume 5, Chapter 4, Table 4.1.
const BIOLOGICAL_WASTE_FACTORS = {
  Composting: {
    ch4: 0.004,
    n2o: 0.00024,
  },
  "Anaerobic digestion": {
    ch4: 0.0008,
    n2o: 0,
  },
};

// IPCC AR6 100-year Global Warming Potentials.
const GWP100 = {
  ch4: 27,
  n2o: 273,
};

const gasDefinitions = [
  {
    key: "co2Flux",
    name: "Carbon Dioxide",
    symbol: "CO₂",
    pathway: "Diffusive air-water flux",
    icon: Cloud,
  },
  {
    key: "ch4DiffusiveFlux",
    name: "Methane",
    symbol: "CH₄",
    pathway: "Diffusive air-water flux",
    icon: Activity,
  },
  {
    key: "ch4EbullitiveFlux",
    name: "Methane",
    symbol: "CH₄",
    pathway: "Ebullitive flux",
    icon: Activity,
  },
  {
    key: "n2oFlux",
    name: "Nitrous Oxide",
    symbol: "N₂O",
    pathway: "Diffusive air-water flux",
    icon: Leaf,
  },
];

function readStorage(key) {
  try {
    const saved = localStorage.getItem(key);
    const parsed = saved ? JSON.parse(saved) : [];
    return Array.isArray(parsed) ? parsed : [];
  } catch (error) {
    console.error(`Unable to read ${key}:`, error);
    return [];
  }
}

function belongsToLake(record, lake) {
  if (!lake) return false;

  if (
    record.lakeId !== undefined &&
    record.lakeId !== null &&
    String(record.lakeId) === String(lake.id)
  ) {
    return true;
  }

  return (
    String(record.lakeName || "").trim().toLowerCase() ===
    String(lake.name || "").trim().toLowerCase()
  );
}

function CarbonEmissions() {
  const [lakes, setLakes] = useState(() => readStorage(LAKES_KEY));
  const [samples, setSamples] = useState(() => readStorage(WATER_KEY));
  const [wasteRecords, setWasteRecords] = useState(() =>
    readStorage(WASTE_KEY)
  );

  const [selectedLakeId, setSelectedLakeId] = useState("");

  useEffect(() => {
    const refresh = () => {
      setLakes(readStorage(LAKES_KEY));
      setSamples(readStorage(WATER_KEY));
      setWasteRecords(readStorage(WASTE_KEY));
    };

    window.addEventListener("focus", refresh);
    window.addEventListener("storage", refresh);

    const interval = window.setInterval(refresh, 1500);

    return () => {
      window.removeEventListener("focus", refresh);
      window.removeEventListener("storage", refresh);
      window.clearInterval(interval);
    };
  }, []);

  const selectedLake = useMemo(() => {
    return lakes.find(
      (lake) => String(lake.id) === String(selectedLakeId)
    ) || null;
  }, [lakes, selectedLakeId]);

  useEffect(() => {
    if (
      selectedLakeId &&
      !lakes.some(
        (lake) => String(lake.id) === String(selectedLakeId)
      )
    ) {
      setSelectedLakeId("");
    }
  }, [lakes, selectedLakeId]);

  const lakeSamples = useMemo(() => {
    if (!selectedLake) return [];

    return samples.filter((record) =>
      belongsToLake(record, selectedLake)
    );
  }, [samples, selectedLake]);

  const lakeWasteRecords = useMemo(() => {
    if (!selectedLake) return [];

    return wasteRecords.filter((record) =>
      belongsToLake(record, selectedLake)
    );
  }, [wasteRecords, selectedLake]);

  const carbonRecords = useMemo(() => {
    return lakeSamples
      .filter((record) => {
        return gasDefinitions.some((gas) => {
          const value = Number(record[gas.key]);
          return (
            record[gas.key] !== "" &&
            record[gas.key] !== null &&
            record[gas.key] !== undefined &&
            Number.isFinite(value)
          );
        });
      })
      .map((record) => ({
        ...record,
        date:
          record.sampledAt ||
          record.date ||
          record.createdAt ||
          "Not specified",
      }));
  }, [lakeSamples]);

  const wastewaterEstimates = useMemo(() => {
    return lakeWasteRecords
      .filter((record) => {
        const category = String(
          record.category || ""
        ).toLowerCase();

        const method = String(
          record.organicTreatmentMethod || ""
        ).toLowerCase();

        const flowM3 = Number(record.wastewaterFlow);
        const bod = Number(record.bod);

        return (
          category === "organic pollution" &&
          flowM3 > 0 &&
          bod >= 0 &&
          Number.isFinite(flowM3) &&
          Number.isFinite(bod) &&
          (
            method.includes("untreated") ||
            method.includes("direct discharge")
          )
        );
      })
      .map((record) => {
        const flowM3 = Number(record.wastewaterFlow);
        const bod = Number(record.bod);

        const organicLoadKgDay =
          flowM3 * bod * 0.001;

        const methaneKgDay =
          organicLoadKgDay * DOMESTIC_WASTEWATER_EF;

        return {
          id: record.id,
          lakeName: record.lakeName,
          date: record.assessedAt,
          flowM3,
          bod,
          organicLoadKgDay,
          methaneKgDay,
          source:
            "IPCC 2019 Refinement, Volume 5, Table 6.3",
        };
      })
      .filter(
        (item) =>
          Number.isFinite(item.methaneKgDay) &&
          item.methaneKgDay >= 0 &&
          Number.isFinite(item.flowM3) &&
          item.flowM3 > 0 &&
          Number.isFinite(item.bod) &&
          item.bod >= 0
      );
  }, [lakeWasteRecords]);

  const totalWastewaterMethane = wastewaterEstimates.reduce(
    (total, item) => total + item.methaneKgDay,
    0
  );

  // SOLID WASTE BIOLOGICAL TREATMENT ESTIMATION

  const solidWasteEstimates = useMemo(() => {
    return lakeWasteRecords
      .filter((record) => {
        const method = record.wasteManagementMethod;
        const factor = BIOLOGICAL_WASTE_FACTORS[method];

        const quantity = Number(record.quantity);
        const biodegradable = Number(
          record.biodegradablePercentage
        );

        return (
          String(record.category || "").toLowerCase() ===
            "solid waste" &&
          Boolean(factor) &&
          Number.isFinite(quantity) &&
          quantity > 0 &&
          ["kg/day", "tonnes/day"].includes(record.unit) &&
          Number.isFinite(biodegradable) &&
          biodegradable >= 0 &&
          biodegradable <= 100
        );
      })
      .map((record) => {
        const quantity = Number(record.quantity);
        const biodegradable = Number(
          record.biodegradablePercentage
        );

        const wasteKgDay =
          record.unit === "tonnes/day"
            ? quantity * 1000
            : quantity;

        const biodegradableWasteKgDay =
          wasteKgDay * (biodegradable / 100);

        const factor =
          BIOLOGICAL_WASTE_FACTORS[
            record.wasteManagementMethod
          ];

        return {
          id: record.id,
          lakeName: record.lakeName,
          date: record.assessedAt,
          method: record.wasteManagementMethod,
          wasteKgDay,
          biodegradableWasteKgDay,
          ch4KgDay:
            biodegradableWasteKgDay * factor.ch4,
          n2oKgDay:
            biodegradableWasteKgDay * factor.n2o,
          source:
            "IPCC 2006 Guidelines, Volume 5, Chapter 4, Table 4.1",
        };
      });
  }, [lakeWasteRecords]);

  const totalSolidWasteCH4 = solidWasteEstimates.reduce(
    (total, item) => total + item.ch4KgDay,
    0
  );

  const totalSolidWasteN2O = solidWasteEstimates.reduce(
    (total, item) => total + item.n2oKgDay,
    0
  );

  // COMBINED LAKE-WISE GREENHOUSE GAS SUMMARY

  const totalEstimatedCH4 =
    totalWastewaterMethane + totalSolidWasteCH4;

  const totalEstimatedN2O =
    totalSolidWasteN2O;

  const wastewaterCO2e =
    totalWastewaterMethane * GWP100.ch4;

  const solidWasteCH4CO2e =
    totalSolidWasteCH4 * GWP100.ch4;

  const solidWasteN2OCO2e =
    totalSolidWasteN2O * GWP100.n2o;

  const totalEstimatedCO2e =
    wastewaterCO2e +
    solidWasteCH4CO2e +
    solidWasteN2OCO2e;
    // SUMMARY COUNTS

  const totalWaterQualitySamples = lakeSamples.length;

  const totalCarbonMeasurements = carbonRecords.length;

  const totalWasteAssessments = lakeWasteRecords.length;

  const totalWastewaterRecords = wastewaterEstimates.length;

  const totalSolidWasteRecords = solidWasteEstimates.length;

  return (
    <div className="carbon-page">
      {/* PAGE HEADER */}

      <div className="carbon-page-header">
        <div>
          <span className="eyebrow">
            ECOSYSTEM MONITORING
          </span>

          <h1>Carbon Emissions</h1>

          <p>
            Monitor greenhouse gas observations and
            estimate emissions from documented waste
            assessment records.
          </p>
        </div>
      </div>

      {/* LAKE SELECTION */}

      <section className="carbon-panel">
        <div className="carbon-panel-heading">
          <div>
            <span className="eyebrow">
              LAKE SELECTION
            </span>

            <h2>Select a Lake</h2>

            <p>
              Choose a registered lake to view its
              greenhouse gas information.
            </p>
          </div>

          <Waves size={28} />
        </div>

        <div className="carbon-form-group">
          <label htmlFor="carbon-lake-select">
            Registered Lake
          </label>

          <select
            id="carbon-lake-select"
            value={selectedLakeId}
            onChange={(event) =>
              setSelectedLakeId(event.target.value)
            }
          >
            <option value="">
              Select a lake
            </option>

            {lakes.map((lake) => (
              <option
                key={lake.id}
                value={String(lake.id)}
              >
                {lake.name}
              </option>
            ))}
          </select>
        </div>

        {selectedLake && (
          <div className="carbon-lake-info">
            <MapPin size={18} />

            <span>
              Currently viewing:{" "}
              <strong>{selectedLake.name}</strong>
            </span>
          </div>
        )}

        {lakes.length === 0 && (
          <div className="carbon-empty-state">
            <Database size={30} />

            <h3>No registered lakes found</h3>

            <p>
              Register a lake in Lake Management
              before viewing carbon information.
            </p>
          </div>
        )}
      </section>

      {/* SUMMARY CARDS */}

      <section className="carbon-summary-grid">
        <div className="carbon-summary-card">
          <div className="carbon-summary-icon">
            <Database size={23} />
          </div>

          <div>
            <span>Water Quality Samples</span>

            <strong>
              {selectedLake
                ? totalWaterQualitySamples
                : 0}
            </strong>

            <small>Recorded samples</small>
          </div>
        </div>

        <div className="carbon-summary-card">
          <div className="carbon-summary-icon">
            <Cloud size={23} />
          </div>

          <div>
            <span>Carbon Measurements</span>

            <strong>
              {selectedLake
                ? totalCarbonMeasurements
                : 0}
            </strong>

            <small>Records with gas observations</small>
          </div>
        </div>

        <div className="carbon-summary-card">
          <div className="carbon-summary-icon">
            <Recycle size={23} />
          </div>

          <div>
            <span>Waste Assessments</span>

            <strong>
              {selectedLake
                ? totalWasteAssessments
                : 0}
            </strong>

            <small>Recorded assessments</small>
          </div>
        </div>
      </section>

      {!selectedLake ? (
        <section className="carbon-panel carbon-empty-state">
          <Waves size={38} />

          <h2>Select a Lake to Continue</h2>

          <p>
            Greenhouse gas observations, waste-related
            estimates and combined emission summaries
            will appear after selecting a lake.
          </p>
        </section>
      ) : (
        <>
          {/* WASTE ASSESSMENT SUMMARY */}

          <section className="carbon-panel">
            <span className="eyebrow">
              WASTE ASSESSMENT
            </span>

            <h2>Waste Assessment Summary</h2>

            <div className="carbon-waste-grid">
              <div className="carbon-waste-card">
                <Trash2 size={23} />

                <h3>Total Waste Records</h3>

                <strong>
                  {totalWasteAssessments}
                </strong>

                <small>Records for selected lake</small>
              </div>

              <div className="carbon-waste-card">
                <Droplets size={23} />

                <h3>Wastewater Records</h3>

                <strong>
                  {totalWastewaterRecords}
                </strong>

                <small>Eligible methane estimates</small>
              </div>

              <div className="carbon-waste-card">
                <Recycle size={23} />

                <h3>Biological Waste Records</h3>

                <strong>
                  {totalSolidWasteRecords}
                </strong>

                <small>Eligible treatment estimates</small>
              </div>
            </div>
          </section>

          {/* DOMESTIC WASTEWATER METHANE */}

          <section className="carbon-panel">
            <div className="carbon-panel-heading">
              <div>
                <span className="eyebrow">
                  WASTEWATER EMISSIONS
                </span>

                <h2>
                  Domestic Wastewater Methane
                </h2>

                <p>
                  Screening estimates from eligible
                  wastewater flow and BOD records.
                </p>
              </div>

              <Droplets size={28} />
            </div>

            <div className="carbon-highlight-card">
              <div>
                <span>
                  Total Estimated Methane
                </span>

                <strong>
                  {totalWastewaterMethane.toFixed(6)}
                </strong>

                <small>kg CH₄/day</small>
              </div>

              <Activity size={34} />
            </div>

            {wastewaterEstimates.length === 0 ? (
              <div className="carbon-empty-state">
                <Droplets size={30} />

                <h3>No eligible wastewater records</h3>

                <p>
                  Add wastewater flow and BOD information
                  in Waste Assessment. Records with
                  untreated or direct discharge methods
                  are included in this estimate.
                </p>
              </div>
            ) : (
              <div className="carbon-waste-list">
                <h3>Wastewater Estimate Details</h3>

                {wastewaterEstimates.map((item) => (
                  <article
                    className="carbon-record-card"
                    key={item.id}
                  >
                    <div>
                      <strong>
                        Wastewater Assessment
                      </strong>

                      <p>
                        Flow: {item.flowM3} m³/day
                      </p>

                      <p>
                        BOD: {item.bod} mg/L
                      </p>

                      <small>
                        Organic load:{" "}
                        {item.organicLoadKgDay.toFixed(6)}
                        {" "}kg/day
                      </small>
                    </div>

                    <div className="carbon-record-value">
                      <strong>
                        {item.methaneKgDay.toFixed(6)}
                      </strong>

                      <small>kg CH₄/day</small>
                    </div>
                  </article>
                ))}
              </div>
            )}

            <p className="carbon-prediction-note">
              Estimation factor:{" "}
              {DOMESTIC_WASTEWATER_EF} kg CH₄/kg BOD.
              This is a screening calculation, not a
              direct measurement of lake methane flux.
            </p>
          </section>

          {/* SOLID WASTE TREATMENT EMISSIONS */}

          <section className="carbon-panel">
            <div className="carbon-panel-heading">
              <div>
                <span className="eyebrow">
                  SOLID WASTE EMISSIONS
                </span>

                <h2>
                  Solid Waste Treatment Emissions
                </h2>

                <p>
                  Estimated methane and nitrous oxide
                  from eligible biological treatment records.
                </p>
              </div>

              <Recycle size={28} />
            </div>

            <div className="carbon-waste-grid">
              <div className="carbon-waste-card">
                <Activity size={23} />

                <h3>Solid Waste CH₄</h3>

                <strong>
                  {totalSolidWasteCH4.toFixed(6)}
                </strong>

                <small>kg CH₄/day</small>
              </div>

              <div className="carbon-waste-card">
                <Leaf size={23} />

                <h3>Solid Waste N₂O</h3>

                <strong>
                  {totalSolidWasteN2O.toFixed(6)}
                </strong>

                <small>kg N₂O/day</small>
              </div>
            </div>

            {solidWasteEstimates.length === 0 ? (
              <div className="carbon-empty-state">
                <Recycle size={30} />

                <h3>No eligible biological waste records</h3>

                <p>
                  Add a solid waste assessment using
                  Composting or Anaerobic digestion
                  as the waste management method.
                </p>
              </div>
            ) : (
              <div className="carbon-waste-list">
                <h3>Solid Waste Estimate Details</h3>

                {solidWasteEstimates.map((item) => (
                  <article
                    className="carbon-record-card"
                    key={item.id}
                  >
                    <div>
                      <strong>{item.method}</strong>

                      <p>
                        Total waste:{" "}
                        {item.wasteKgDay.toFixed(3)}
                        {" "}kg/day
                      </p>

                      <p>
                        Biodegradable waste:{" "}
                        {item.biodegradableWasteKgDay.toFixed(3)}
                        {" "}kg/day
                      </p>
                    </div>

                    <div className="carbon-record-value">
                      <strong>
                        {item.ch4KgDay.toFixed(6)}
                      </strong>

                      <small>kg CH₄/day</small>

                      <strong>
                        {item.n2oKgDay.toFixed(6)}
                      </strong>

                      <small>kg N₂O/day</small>
                    </div>
                  </article>
                ))}
              </div>
            )}

            <p className="carbon-prediction-note">
              Emission factors are applied to the
              biodegradable portion of eligible waste.
              Other waste management methods are not
              included in these calculations.
            </p>
          </section>
                      {/* COMBINED GREENHOUSE GAS SUMMARY */}

          <section className="carbon-panel">
            <div className="carbon-panel-heading">
              <div>
                <span className="eyebrow">
                  LAKE-WISE GREENHOUSE GAS SUMMARY
                </span>

                <h2>Combined Emission Estimates</h2>

                <p>
                  Combined daily greenhouse gas estimates
                  from eligible wastewater and solid waste
                  assessment records.
                </p>
              </div>

              <Cloud size={28} />
            </div>

            <div className="carbon-waste-grid">
              <div className="carbon-waste-card">
                <Activity size={23} />

                <h3>Total Estimated CH₄</h3>

                <strong>
                  {totalEstimatedCH4.toFixed(6)}
                </strong>

                <small>kg CH₄/day</small>
              </div>

              <div className="carbon-waste-card">
                <Leaf size={23} />

                <h3>Total Estimated N₂O</h3>

                <strong>
                  {totalEstimatedN2O.toFixed(6)}
                </strong>

                <small>kg N₂O/day</small>
              </div>

              <div className="carbon-waste-card">
                <Cloud size={23} />

                <h3>Total Estimated CO₂e</h3>

                <strong>
                  {totalEstimatedCO2e.toFixed(6)}
                </strong>

                <small>kg CO₂e/day</small>
              </div>
            </div>

            <div className="carbon-waste-list">
              <h3>Emission Source Breakdown</h3>

              <article className="carbon-record-card">
                <div>
                  <strong>Domestic Wastewater</strong>

                  <p>Methane contribution</p>
                </div>

                <div className="carbon-record-value">
                  <strong>
                    {wastewaterCO2e.toFixed(6)}
                  </strong>

                  <small>kg CO₂e/day</small>
                </div>
              </article>

              <article className="carbon-record-card">
                <div>
                  <strong>Solid Waste — CH₄</strong>

                  <p>Biological treatment</p>
                </div>

                <div className="carbon-record-value">
                  <strong>
                    {solidWasteCH4CO2e.toFixed(6)}
                  </strong>

                  <small>kg CO₂e/day</small>
                </div>
              </article>

              <article className="carbon-record-card">
                <div>
                  <strong>Solid Waste — N₂O</strong>

                  <p>Biological treatment</p>
                </div>

                <div className="carbon-record-value">
                  <strong>
                    {solidWasteN2OCO2e.toFixed(6)}
                  </strong>

                  <small>kg CO₂e/day</small>
                </div>
              </article>
            </div>

            <p className="carbon-prediction-note">
              GWP100 factors used: CH₄ = 27 and N₂O = 273
              (IPCC AR6). These values convert estimated
              gas masses into CO₂-equivalent emissions.
              They are screening estimates based on eligible
              waste records, not measured lake emissions.
            </p>
          </section>

          {/* GREENHOUSE GAS MEASUREMENTS */}

          <section className="carbon-panel">
            <div className="carbon-panel-heading">
              <div>
                <span className="eyebrow">
                  FIELD OBSERVATIONS
                </span>

                <h2>Greenhouse Gas Measurements</h2>

                <p>
                  Recorded greenhouse gas observations
                  for the selected lake.
                </p>
              </div>

              <Database size={28} />
            </div>

            {carbonRecords.length === 0 ? (
              <div className="carbon-empty-state">
                <Database size={30} />

                <h3>No greenhouse gas measurements</h3>

                <p>
                  No measured CO₂, CH₄ or N₂O
                  observations have been recorded
                  for this lake.
                </p>
              </div>
            ) : (
              <div className="carbon-waste-list">
                {carbonRecords.map((record, index) => (
                  <article
                    className="carbon-record-card"
                    key={record.id || index}
                  >
                    <div>
                      <strong>
                        Measurement #{index + 1}
                      </strong>

                      <p>
                        Date: {record.date}
                      </p>

                      <p>
                        Location:{" "}
                        {record.location || "Not specified"}
                      </p>

                      <p>
                        Method:{" "}
                        {record.method || "Not specified"}
                      </p>
                    </div>

                    <div className="carbon-record-value">
                      {gasDefinitions.map((gas) => {
                        const value = record[gas.key];

                        if (
                          value === "" ||
                          value === null ||
                          value === undefined ||
                          !Number.isFinite(Number(value))
                        ) {
                          return null;
                        }

                        return (
                          <div key={gas.key}>
                            <strong>
                              {Number(value).toFixed(6)}
                            </strong>

                            <small>
                              {gas.symbol}
                            </small>
                          </div>
                        );
                      })}
                    </div>
                  </article>
                ))}
              </div>
            )}
          </section>

          {/* RECORDED OBSERVATIONS */}

          <section className="carbon-panel">
            <div className="carbon-panel-heading">
              <div>
                <span className="eyebrow">
                  DATA RECORDS
                </span>

                <h2>Recorded Observations</h2>

                <p>
                  Overview of the available water quality
                  and waste assessment records.
                </p>
              </div>

              <CheckCircle2 size={28} />
            </div>

            <div className="carbon-waste-grid">
              <div className="carbon-waste-card">
                <Droplets size={23} />

                <h3>Water Quality</h3>

                <strong>
                  {totalWaterQualitySamples}
                </strong>

                <small>Available records</small>
              </div>

              <div className="carbon-waste-card">
                <Recycle size={23} />

                <h3>Waste Assessments</h3>

                <strong>
                  {totalWasteAssessments}
                </strong>

                <small>Available records</small>
              </div>

              <div className="carbon-waste-card">
                <Cloud size={23} />

                <h3>Measured Gas Records</h3>

                <strong>
                  {totalCarbonMeasurements}
                </strong>

                <small>Available observations</small>
              </div>
            </div>
          </section>

          {/* PREDICTION WORKFLOW */}

          <section className="carbon-panel">
            <div className="carbon-panel-heading">
              <div>
                <span className="eyebrow">
                  MACHINE LEARNING
                </span>

                <h2>Prediction Workflow</h2>

                <p>
                  Planned greenhouse gas prediction
                  workflow for the EcoLake platform.
                </p>
              </div>

              <Activity size={28} />
            </div>

            <div className="carbon-waste-grid">
              <div className="carbon-waste-card">
                <Cloud size={23} />

                <h3>CO₂ Prediction</h3>

                <strong>Pending</strong>

                <small>Model validation required</small>
              </div>

              <div className="carbon-waste-card">
                <Activity size={23} />

                <h3>CH₄ Prediction</h3>

                <strong>Pending</strong>

                <small>Model validation required</small>
              </div>

              <div className="carbon-waste-card">
                <Leaf size={23} />

                <h3>CO₂e Prediction</h3>

                <strong>Pending</strong>

                <small>Validated gas estimates required</small>
              </div>
            </div>

            <p className="carbon-prediction-note">
              Predictions will be displayed only after
              model evaluation and validation using
              suitable documented datasets. Preliminary
              reservoir models must not be treated as
              validated models for Kerala lakes.
            </p>
          </section>

          {/* SCIENTIFIC METHODOLOGY */}

          <section className="carbon-panel">
            <div className="carbon-panel-heading">
              <div>
                <span className="eyebrow">
                  SCIENTIFIC TRANSPARENCY
                </span>

                <h2>Scientific Methodology</h2>
              </div>

              <Database size={28} />
            </div>

            <div className="carbon-methodology-list">
              <article className="carbon-record-card">
                <div>
                  <strong>
                    Wastewater methane estimation
                  </strong>

                  <p>
                    BOD load × wastewater methane
                    emission factor.
                  </p>
                </div>
              </article>

              <article className="carbon-record-card">
                <div>
                  <strong>
                    Solid waste gas estimation
                  </strong>

                  <p>
                    Biodegradable waste mass ×
                    treatment-specific emission factor.
                  </p>
                </div>
              </article>

              <article className="carbon-record-card">
                <div>
                  <strong>
                    Carbon dioxide equivalent
                  </strong>

                  <p>
                    CH₄ mass × CH₄ GWP100 plus
                    N₂O mass × N₂O GWP100.
                  </p>
                </div>
              </article>
            </div>

            <p className="carbon-prediction-note">
              Estimates depend on the available records,
              selected treatment methods and documented
              emission factors. Missing data are not
              treated as zero measured emissions.
              Measured lake gas observations are kept
              separate from waste-related screening estimates.
            </p>
          </section>
        </>
      )}
    </div>
  );
}

export default CarbonEmissions;