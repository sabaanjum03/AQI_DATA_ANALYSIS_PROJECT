
// import { useEffect, useState } from "react";
// import { CheckCircle2, AlertCircle, Menu, X } from "lucide-react";

// import Sidebar from "./components/Sidebar";

// import Overview from "./pages/Overview";
// import CityAnalysis from "./pages/CityAnalysis";
// import PollutantAnalysis from "./pages/PollutantAnalysis";
// import HistoricalTrends from "./pages/HistoricalTrends";
// import MonitoringStations from "./pages/MonitoringStations";

// import { getHealth } from "./services/api";

// import "./App.css";

// const pages = {
//   overview: Overview,
//   cities: CityAnalysis,
//   pollutants: PollutantAnalysis,
//   historical: HistoricalTrends,
//   stations: MonitoringStations,
// };

// function App() {
//   const [page, setPage] = useState("overview");
//   const [health, setHealth] = useState(null);
//   const [sidebarOpen, setSidebarOpen] = useState(false);

//   useEffect(() => {
//     async function checkHealth() {
//       try {
//         const result = await getHealth();
//         setHealth(result);
//       } catch (error) {
//         console.error("Health check failed:", error);
//         setHealth(null);
//       }
//     }

//     checkHealth();

//     const interval = setInterval(checkHealth, 30000);

//     return () => clearInterval(interval);
//   }, []);

//   const CurrentPage = pages[page] || Overview;

//   function navigateTo(nextPage) {
//     setPage(nextPage);
//     setSidebarOpen(false);
//     window.scrollTo({ top: 0, behavior: "smooth" });
//   }

//   return (
//     <div className="app-layout">
//       <div className={`sidebar-wrapper ${sidebarOpen ? "open" : ""}`}>
//         <Sidebar
//           page={page}
//           setPage={navigateTo}
//           health={health}
//         />
//       </div>

//       {sidebarOpen && (
//         <div
//           className="sidebar-overlay"
//           onClick={() => setSidebarOpen(false)}
//         />
//       )}

//       <main className="main-content">
//         <div className="mobile-header">
//           <button
//             className="mobile-menu-btn"
//             onClick={() => setSidebarOpen(!sidebarOpen)}
//           >
//             {sidebarOpen ? <X /> : <Menu />}
//           </button>

//           <strong>AQI360</strong>
//         </div>

//         <div className="page-content">
//           <div className="connection-banner">
//             {health?.status === "healthy" ? (
//               <>
//                 <CheckCircle2 size={16} />
//                 Backend Connected
//               </>
//             ) : (
//               <>
//                 <AlertCircle size={16} />
//                 Backend Connection Unavailable
//               </>
//             )}
//           </div>

//           <CurrentPage />
//         </div>

//         <footer className="dashboard-footer">
//           <span>
//             AQI360 — Air Quality Monitoring & Analytics
//           </span>

//           <span>© 2026 AQI360</span>
//         </footer>
//       </main>
//     </div>
//   );
// }

// export default App;







import { useEffect, useState } from "react";
import { CheckCircle2, AlertCircle, Menu, X } from "lucide-react";

import Sidebar from "./components/Sidebar";

import Overview from "./pages/Overview";
import CityAnalysis from "./pages/CityAnalysis";
import PollutantAnalysis from "./pages/PollutantAnalysis";
import HistoricalTrends from "./pages/HistoricalTrends";
import MonitoringStations from "./pages/MonitoringStations";
import DailyPollutionAnalysis from "./pages/DailyPollutionAnalysis";
import DataQuality from "./pages/DataQuality";
import { getHealth } from "./services/api";

import "./App.css";

const pages = {
  overview: Overview,
  cities: CityAnalysis,
  pollutants: PollutantAnalysis,
  historical: HistoricalTrends,
  stations: MonitoringStations,
  daily: DailyPollutionAnalysis,
  quality: DataQuality,
};

function App() {
  const [page, setPage] = useState("overview");
  const [health, setHealth] = useState(null);
  const [sidebarOpen, setSidebarOpen] = useState(false);

  useEffect(() => {
    async function checkHealth() {
      try {
        const result = await getHealth();
        setHealth(result);
      } catch (error) {
        console.error("Health check failed:", error);
        setHealth(null);
      }
    }

    checkHealth();

    const interval = setInterval(checkHealth, 30000);

    return () => clearInterval(interval);
  }, []);

  const CurrentPage = pages[page] || Overview;

  function navigateTo(nextPage) {
    setPage(nextPage);
    setSidebarOpen(false);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  return (
    <div className="app-layout">
      <div className={`sidebar-wrapper ${sidebarOpen ? "open" : ""}`}>
        <Sidebar
          page={page}
          setPage={navigateTo}
          health={health}
        />
      </div>

      {sidebarOpen && (
        <div
          className="sidebar-overlay"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      <main className="main-content">
        <div className="mobile-header">
          <button
            className="mobile-menu-btn"
            onClick={() => setSidebarOpen(!sidebarOpen)}
          >
            {sidebarOpen ? <X /> : <Menu />}
          </button>

          <strong>AQI360</strong>
        </div>

        <div className="page-content">
          <div className="connection-banner">
            {health?.status === "healthy" ? (
              <>
                <CheckCircle2 size={16} />
                Backend Connected
              </>
            ) : (
              <>
                <AlertCircle size={16} />
                Backend Connection Unavailable
              </>
            )}
          </div>

          <CurrentPage />
        </div>

        <footer className="dashboard-footer">
          <span>
            AQI360 — Air Quality Monitoring & Analytics
          </span>

          <span>© 2026 AQI360</span>
        </footer>
      </main>
    </div>
  );
}

export default App;
