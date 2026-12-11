import { useState } from "react";
import PageHeader from "../components/common/PageHeader";
import Card from "../components/common/Card";
import Button from "../components/common/Button";
import { api } from "../services/api";

const UploadData = () => {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const submit = async (event) => {
    event.preventDefault();
    if (!file) return;
    setError("");
    setResult(null);
    setLoading(true);
    try {
      const response = await api.uploadCsv(file);
      setResult(response.dataset);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader title="Upload Data" subtitle="Add a CSV dataset to your private AIDO workspace." breadcrumbs={[{ label: "Home", href: "/" }, { label: "Upload Data" }]} />
      <Card title="Upload a CSV">
        <form onSubmit={submit} className="space-y-4">
          <label htmlFor="dataset-file" className="block text-sm font-medium text-gray-700">CSV file (up to 10 MB)</label>
          <input id="dataset-file" type="file" accept=".csv,text/csv" onChange={(event) => { setFile(event.target.files?.[0] || null); setResult(null); setError(""); }} className="block w-full rounded border border-gray-300 p-3 text-sm" />
          {file && <p className="text-sm text-gray-500">{file.name} · {(file.size / 1024).toFixed(1)} KB</p>}
          {error && <p role="alert" className="text-sm text-red-700">{error}</p>}
          <Button type="submit" disabled={!file || loading}>{loading ? "Profiling dataset…" : "Upload and profile"}</Button>
        </form>
      </Card>
      {result && <Card title="Dataset ready">
        <p className="mb-4 text-sm text-gray-600">{result.name}: {result.rowCount.toLocaleString()} rows across {result.columnCount} columns.</p>
        <div className="grid gap-3 sm:grid-cols-3">
          <p className="rounded bg-gray-50 p-3">Completeness <strong className="block">{result.quality.completeness}%</strong></p>
          <p className="rounded bg-gray-50 p-3">Missing cells <strong className="block">{result.quality.missingCells.toLocaleString()}</strong></p>
          <p className="rounded bg-gray-50 p-3">Duplicate rows <strong className="block">{result.quality.duplicateRows.toLocaleString()}</strong></p>
        </div>
      </Card>}
    </div>
  );
};

export default UploadData;
