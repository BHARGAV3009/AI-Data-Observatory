import { useEffect, useMemo, useState } from "react";
import PageHeader from "../components/common/PageHeader";
import Card from "../components/common/Card";
import Button from "../components/common/Button";
import { api } from "../services/api";

const FraudDetection = () => {
  const [datasets, setDatasets] = useState([]);
  const [model, setModel] = useState(null);
  const [selectedId, setSelectedId] = useState("");
  const [runs, setRuns] = useState([]);
  const [currentRun, setCurrentRun] = useState(null);
  const [loading, setLoading] = useState(true);
  const [scoring, setScoring] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.allSettled([api.get("/datasets"), api.get("/ml/fraud/status")]).then(([datasetResult, modelResult]) => {
      if (datasetResult.status === "fulfilled") {
        const items = datasetResult.value.datasets;
        setDatasets(items);
        if (items[0]) setSelectedId(items[0].id);
      } else {
        setError(datasetResult.reason.message);
      }
      if (modelResult.status === "fulfilled") setModel(modelResult.value);
      else setModel({ available: false, error: modelResult.reason.message });
      setLoading(false);
    });
  }, []);

  const compatibleDatasets = useMemo(() => {
    if (!model?.featureColumns) return [];
    return datasets.filter((dataset) => model.featureColumns.every((name) => dataset.columns.some((column) => column.name === name)));
  }, [datasets, model]);
  const selectedDataset = compatibleDatasets.find((dataset) => dataset.id === selectedId);

  useEffect(() => {
    if (!selectedDataset) return undefined;
    let cancelled = false;
    api.get(`/datasets/${selectedDataset.id}/fraud-scans`)
      .then(({ runs: savedRuns }) => { if (!cancelled) setRuns(savedRuns); })
      .catch((requestError) => { if (!cancelled) setError(requestError.message); });
    return () => { cancelled = true; };
  }, [selectedDataset]);

  const runScoring = async () => {
    if (!selectedDataset) return;
    setError("");
    setScoring(true);
    try {
      const { run } = await api.post(`/datasets/${selectedDataset.id}/fraud-scans`, {});
      setCurrentRun(run);
      setRuns((existing) => [run, ...existing.filter((item) => item.id !== run.id)].slice(0, 20));
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setScoring(false);
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader title="Fraud Detection" subtitle="Find transactions that may need a closer look." breadcrumbs={[{ label: "Home", href: "/" }, { label: "Fraud Detection" }]} />
      <div className="callout callout-warning text-sm">
        <strong>Use flags as review signals.</strong> This experimental model learned from one historical credit-card dataset. Its scores are not calibrated probabilities, and a flag is not proof of fraud. Check the original transaction before taking action.
      </div>

      {error && <p role="alert" className="callout callout-danger text-sm">{error}</p>}
      {loading && <Card title="Connecting to AIDO-ML"><p className="text-sm text-gray-500">Checking model availability and compatible uploads…</p></Card>}

      {!loading && model && (
        <Card
          title="Fraud review model"
          subtitle={model.available ? `${model.modelName} · ${model.modelVersion}` : "Model service status"}
          headerAction={<span className={`status-pill ${model.available ? "status-good" : "status-critical"}`}>{model.available ? "Ready" : "Unavailable"}</span>}
        >
          {model.available ? (
            <>
              <p className="text-sm text-gray-600">Select an upload with the required transaction features, then score it to find rows for manual review.</p>
              <label htmlFor="fraud-dataset" className="mt-5 block text-sm font-semibold">Choose a compatible dataset</label>
              <div className="mt-2 flex flex-col gap-3 sm:flex-row sm:items-center">
                <select id="fraud-dataset" value={selectedDataset?.id || ""} onChange={(event) => { setSelectedId(event.target.value); setCurrentRun(null); setRuns([]); setError(""); }} className="min-w-0 flex-1 rounded-lg border border-gray-300 bg-white px-3 py-2.5 text-sm" disabled={compatibleDatasets.length === 0}>
                  {compatibleDatasets.map((dataset) => <option key={dataset.id} value={dataset.id}>{dataset.name} · {dataset.rowCount.toLocaleString()} rows</option>)}
                </select>
                <Button disabled={scoring || !selectedDataset} onClick={runScoring}>{scoring ? "Reviewing transactions…" : "Score for review"}</Button>
              </div>
              {compatibleDatasets.length === 0 ? (
                <div className="callout callout-info mt-4 text-sm">No compatible upload yet. Add a CSV with all 29 required features (V1–V28 and Amount). Each review can score up to 20,000 rows.</div>
              ) : (
                <details className="mt-4 text-sm text-gray-500">
                  <summary className="cursor-pointer font-medium text-[var(--color-info)]">What data does the model use?</summary>
                  <p className="mt-2">Required: V1–V28 and Amount. Optional Time and Class columns are not sent as model features.</p>
                </details>
              )}
            </>
          ) : (
            <div className="callout callout-danger text-sm">{model.error || "AIDO-ML is not running. Start the model service and check that its trained artifact is available."}</div>
          )}
        </Card>
      )}

      {currentRun && (
        <Card title="Scan results" subtitle={`Scored ${currentRun.rowsScored.toLocaleString()} transactions · ${currentRun.modelName} ${currentRun.modelVersion}`}>
          <div className="grid gap-4 sm:grid-cols-3">
            <div className={`metric-tile ${currentRun.flaggedCount ? "metric-attention" : "metric-good"}`}><p className="text-sm font-medium text-gray-500">Rows to review</p><strong className="mt-2 block text-3xl tabular-nums">{currentRun.flaggedCount.toLocaleString()}</strong><p className="mt-1 text-xs text-gray-500">Out of {currentRun.rowsScored.toLocaleString()} transactions</p></div>
            <div className={`metric-tile ${currentRun.flaggedCount ? "metric-attention" : "metric-good"}`}><p className="text-sm font-medium text-gray-500">Share flagged</p><strong className="mt-2 block text-3xl tabular-nums">{currentRun.flaggedRate}%</strong><p className="mt-1 text-xs text-gray-500">This dataset only</p></div>
            <div className="metric-tile metric-info"><p className="text-sm font-medium text-gray-500">Review limit</p><strong className="mt-2 block text-3xl tabular-nums">20,000</strong><p className="mt-1 text-xs text-gray-500">Maximum rows per scan</p></div>
          </div>
          <div className={`callout mt-5 ${currentRun.flaggedCount ? "callout-warning" : "callout-success"}`}>
            <strong>{currentRun.flaggedCount ? "Review recommended" : "No rows flagged"}</strong>
            <p className="mt-1 text-sm">{currentRun.flaggedCount ? `${currentRun.flaggedCount.toLocaleString()} rows were ranked for review. Compare them with the source records; the model does not confirm fraud.` : "The model did not flag any rows in this scan. This does not guarantee every transaction is legitimate."}</p>
          </div>
          {currentRun.topCandidates.length > 0 && (
            <div className="mt-6">
              <h3 className="mb-3 font-semibold">Highest-ranked rows to review</h3>
              <div className="table-wrap"><table className="data-table min-w-full"><thead><tr><th>CSV row</th><th className="numeric-cell">Model ranking score</th><th>Next step</th></tr></thead><tbody>{currentRun.topCandidates.map((candidate) => <tr key={candidate.rowNumber}><td className="font-semibold">{candidate.rowNumber}</td><td className="numeric-cell font-mono">{candidate.modelScore.toFixed(5)}</td><td><span className="status-pill status-attention">Review source row</span></td></tr>)}</tbody></table></div>
              <p className="mt-3 text-xs text-gray-500">Scores rank rows for review; they are not percentages or calibrated probabilities.</p>
            </div>
          )}
        </Card>
      )}

      {runs.length > 0 && (
        <Card title="Recent scans" subtitle="Saved review summaries for this upload.">
          <div className="table-wrap"><table className="data-table min-w-full"><thead><tr><th>Run time</th><th className="numeric-cell">Scanned</th><th className="numeric-cell">Flagged</th><th>Model version</th></tr></thead><tbody>{runs.map((run) => <tr key={run.id}><td>{new Date(run.createdAt).toLocaleString()}</td><td className="numeric-cell">{run.rowsScored.toLocaleString()}</td><td className="numeric-cell"><span className={`status-pill ${run.flaggedCount ? "status-attention" : "status-good"}`}>{run.flaggedCount.toLocaleString()} ({run.flaggedRate}%)</span></td><td>{run.modelVersion}</td></tr>)}</tbody></table></div>
        </Card>
      )}
    </div>
  );
};

export default FraudDetection;
