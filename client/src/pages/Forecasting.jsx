import { useEffect, useState } from "react";
import PageHeader from "../components/common/PageHeader";
import Card from "../components/common/Card";
import Button from "../components/common/Button";
import { api } from "../services/api";

const defaultTimeColumn = (columns = []) => columns.find((column) => /date|time|timestamp|year/i.test(column.name))?.name || columns[0]?.name || "";
const numericColumns = (dataset) => dataset?.columns.filter((column) => column.type === "number") || [];
const defaultTargetColumn = (dataset, timeColumn) => numericColumns(dataset).find((column) => column.name !== timeColumn)?.name || "";

const Forecasting = () => {
  const [datasets, setDatasets] = useState([]);
  const [datasetId, setDatasetId] = useState("");
  const [timeColumn, setTimeColumn] = useState("");
  const [targetColumn, setTargetColumn] = useState("");
  const [horizon, setHorizon] = useState(5);
  const [forecast, setForecast] = useState(null);
  const [savedRuns, setSavedRuns] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    api.get("/datasets").then(({ datasets: items }) => {
      setDatasets(items);
      const first = items[0];
      if (!first) return;
      setDatasetId(first.id);
      setTimeColumn(defaultTimeColumn(first.columns));
      setTargetColumn(defaultTargetColumn(first, defaultTimeColumn(first.columns)));
      api.get(`/datasets/${first.id}/forecasts`).then(({ runs }) => setSavedRuns(runs)).catch(() => {});
    }).catch((requestError) => setError(requestError.message));
  }, []);

  const selectedDataset = datasets.find((dataset) => dataset.id === datasetId);
  const chooseDataset = (id) => {
    const dataset = datasets.find((item) => item.id === id);
    setDatasetId(id);
    setTimeColumn(defaultTimeColumn(dataset?.columns));
    setTargetColumn(defaultTargetColumn(dataset, defaultTimeColumn(dataset?.columns)));
    setForecast(null);
    setSavedRuns([]);
    api.get(`/datasets/${id}/forecasts`).then(({ runs }) => setSavedRuns(runs)).catch((requestError) => setError(requestError.message));
  };

  const runForecast = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      const { run } = await api.post(`/datasets/${datasetId}/forecasts`, { timeColumn, targetColumn, horizon: Number(horizon) });
      setForecast(run);
      setSavedRuns((current) => [run, ...current].slice(0, 20));
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  };

  return <div className="space-y-6">
    <PageHeader title="Forecasting" subtitle="Generate a simple, inspectable trend extrapolation from a time series." breadcrumbs={[{ label: "Home", href: "/" }, { label: "Forecasting" }]} />
    <div className="callout callout-warning text-sm"><strong>Forecast guide:</strong> this simple trend extends the pattern in your file. It does not model seasons or show a confidence range, so treat the values as a starting point—not a promise.</div>
    {error && <p role="alert" className="callout callout-danger text-sm">{error}</p>}
    {selectedDataset ? <Card title="Configure a forecast">
      <form onSubmit={runForecast} className="space-y-4">
        <label className="block text-sm font-medium">Dataset<select value={datasetId} onChange={(event) => chooseDataset(event.target.value)} className="mt-1 block w-full rounded border border-gray-300 p-2">{datasets.map((dataset) => <option key={dataset.id} value={dataset.id}>{dataset.name}</option>)}</select></label>
        <label className="block text-sm font-medium">Time column<select required value={timeColumn} onChange={(event) => { const next = event.target.value; setTimeColumn(next); if (targetColumn === next) setTargetColumn(defaultTargetColumn(selectedDataset, next)); }} className="mt-1 block w-full rounded border border-gray-300 p-2">{(selectedDataset?.columns || []).map((column) => <option key={column.name} value={column.name}>{column.name} · {column.type}</option>)}</select></label>
        <label className="block text-sm font-medium">Numeric value to forecast<select required value={targetColumn} onChange={(event) => setTargetColumn(event.target.value)} className="mt-1 block w-full rounded border border-gray-300 p-2">{numericColumns(selectedDataset).map((column) => <option key={column.name} value={column.name}>{column.name}</option>)}</select></label>
        <label className="block text-sm font-medium">Periods ahead<input type="number" min="1" max="30" value={horizon} onChange={(event) => setHorizon(event.target.value)} className="mt-1 block w-full rounded border border-gray-300 p-2" /></label>
        <Button type="submit" disabled={loading || !targetColumn || !timeColumn}>{loading ? "Calculating…" : "Generate baseline forecast"}</Button>
      </form>
    </Card> : !error && <Card title="No datasets yet"><p className="text-sm text-gray-500">Upload a CSV containing a time column and numeric measure to begin.</p></Card>}
    {forecast && <Card title="Forecast results" subtitle={`Estimated ${forecast.targetColumn} for the next ${forecast.horizon} periods.`}>
      <div className="grid gap-4 sm:grid-cols-3">
        <div className="metric-tile metric-info"><p className="text-sm font-medium text-gray-500">History used</p><strong className="mt-2 block text-3xl tabular-nums">{forecast.observationsUsed.toLocaleString()}</strong><p className="mt-1 text-xs text-gray-500">Past observations</p></div>
        <div className="metric-tile metric-info"><p className="text-sm font-medium text-gray-500">Trend error</p><strong className="mt-2 block text-3xl tabular-nums">{Number(forecast.holdout.linearTrendMae).toLocaleString(undefined, { maximumFractionDigits: 2 })}</strong><p className="mt-1 text-xs text-gray-500">Average holdout error (MAE)</p></div>
        <div className="metric-tile metric-info"><p className="text-sm font-medium text-gray-500">Simple baseline error</p><strong className="mt-2 block text-3xl tabular-nums">{Number(forecast.holdout.lastValueBaselineMae).toLocaleString(undefined, { maximumFractionDigits: 2 })}</strong><p className="mt-1 text-xs text-gray-500">Last value carried forward</p></div>
      </div>
      <div className={`callout mt-5 ${Number(forecast.holdout.linearTrendMae) <= Number(forecast.holdout.lastValueBaselineMae) ? "callout-success" : "callout-warning"}`}>
        <strong>{Number(forecast.holdout.linearTrendMae) <= Number(forecast.holdout.lastValueBaselineMae) ? "Trend beat the simple baseline" : "Simple baseline was more accurate"}</strong>
        <p className="mt-1 text-sm">This comparison uses a small holdout from the same dataset. It helps you judge the fit, but does not guarantee future accuracy.</p>
      </div>
      <div className="mt-6"><h3 className="mb-3 font-semibold">Estimated future values</h3><div className="table-wrap"><table className="data-table min-w-full"><thead><tr><th>Future period</th><th className="numeric-cell">Estimated {forecast.targetColumn}</th></tr></thead><tbody>{forecast.predictions.map((point, index) => <tr key={index}><td>{String(point.time)}</td><td className="numeric-cell font-semibold">{Number(point.value).toLocaleString(undefined, { maximumFractionDigits: 3 })}</td></tr>)}</tbody></table></div></div>
      <p className="mt-4 text-xs text-gray-500">{forecast.caveat}</p>
    </Card>}
    {savedRuns.length > 0 && <Card title="Saved forecast runs" subtitle="Forecasts already generated for this dataset."><div className="table-wrap"><table className="data-table min-w-full"><thead><tr><th>Run time</th><th>Measure</th><th>Time field</th><th className="numeric-cell">Periods ahead</th></tr></thead><tbody>{savedRuns.map((run) => <tr key={run.id}><td>{new Date(run.createdAt).toLocaleString()}</td><td className="font-semibold">{run.targetColumn}</td><td>{run.timeColumn}</td><td className="numeric-cell">{run.horizon}</td></tr>)}</tbody></table></div></Card>}
  </div>;
};

export default Forecasting;
