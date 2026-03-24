import { BrowserRouter, Routes, Route } from 'react-router-dom';
import AppShell from './components/layout/AppShell';
import DashboardPage from './components/dashboard/DashboardPage';
import DisclosureExplorer from './components/disclosure/DisclosureExplorer';
import SimulationPage from './components/simulation/SimulationPage';
import ValuationPage from './components/valuation/ValuationPage';
import EventTracker from './components/events/EventTracker';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<AppShell />}>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/disclosures" element={<DisclosureExplorer />} />
          <Route path="/simulation" element={<SimulationPage />} />
          <Route path="/valuation" element={<ValuationPage />} />
          <Route path="/events" element={<EventTracker />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
