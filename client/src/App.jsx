import { Routes, Route, Navigate } from "react-router-dom";
import { ROUTES } from "./constants/routes";
import PageContainer from "./components/layout/PageContainer";
import ProtectedRoute from "./components/layout/ProtectedRoute";
import Intro from "./pages/Intro";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import UploadData from "./pages/UploadData";
import DataQuality from "./pages/DataQuality";
import Analytics from "./pages/Analytics";
import AIInsights from "./pages/AIInsights";
import FraudDetection from "./pages/FraudDetection";
import Reports from "./pages/Reports";
import Forecasting from "./pages/Forecasting";
import Settings from "./pages/Settings";

const App = () => {
  return (
    <Routes>
      <Route path={ROUTES.HOME} element={<Intro />} />
      <Route path={ROUTES.LOGIN} element={<Login />} />
      <Route element={<ProtectedRoute />}>
        <Route element={<PageContainer />}>
          <Route path={ROUTES.DASHBOARD} element={<Dashboard />} />
          <Route path={ROUTES.UPLOAD_DATA} element={<UploadData />} />
          <Route path={ROUTES.DATA_QUALITY} element={<DataQuality />} />
          <Route path={ROUTES.ANALYTICS} element={<Analytics />} />
          <Route path={ROUTES.FORECASTING} element={<Forecasting />} />
          <Route path={ROUTES.AI_INSIGHTS} element={<AIInsights />} />
          <Route path={ROUTES.FRAUD_DETECTION} element={<FraudDetection />} />
          <Route path={ROUTES.REPORTS} element={<Reports />} />
          <Route path={ROUTES.SETTINGS} element={<Settings />} />
        </Route>
      </Route>
      <Route path="*" element={<Navigate to={ROUTES.HOME} replace />} />
    </Routes>
  );
};

export default App;
