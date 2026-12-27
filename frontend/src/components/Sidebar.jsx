
// import {
//   Wind,
//   LayoutDashboard,
//   Building2,
//   FlaskConical,
//   TrendingUp,
//   MapPin,
//   Activity,
// } from "lucide-react";

// const menuItems = [
//   { id: "overview", label: "Overview", icon: LayoutDashboard },
//   { id: "cities", label: "City Analysis", icon: Building2 },
//   { id: "pollutants", label: "Pollutant Analysis", icon: FlaskConical },
//   { id: "historical", label: "Historical Trends", icon: TrendingUp },
//   { id: "stations", label: "Monitoring Stations", icon: MapPin },
// ];

// export default function Sidebar({ page, setPage, health }) {
//   return (
//     <aside className="sidebar">
//       <div className="brand">
//         <div className="brand-icon">
//           <Wind size={25} />
//         </div>
//         <div>
//           <h2>AQI360</h2>
//           <span>Air Quality Analytics</span>
//         </div>
//       </div>

//       <p className="nav-label">MAIN MENU</p>

//       <nav className="navigation">
//         {menuItems.map(({ id, label, icon: Icon }) => (
//           <button
//             key={id}
//             className={`nav-item ${page === id ? "active" : ""}`}
//             onClick={() => setPage(id)}
//           >
//             <Icon size={19} />
//             <span>{label}</span>
//           </button>
//         ))}
//       </nav>

//       <div className="sidebar-bottom">
//         <div className="system-status">
//           <span
//             className={`status-dot ${
//               health?.status === "healthy" ? "" : "offline"
//             }`}
//           />
//           <div>
//             <strong>
//               {health?.status === "healthy"
//                 ? "System Online"
//                 : "System Offline"}
//             </strong>
//             <small>Database connection status</small>
//           </div>
//         </div>

//         <p>AQI360 Analytics © 2026</p>
//       </div>
//     </aside>
//   );
// }







import {
  Wind,
  LayoutDashboard,
  Building2,
  FlaskConical,
  TrendingUp,
  MapPin,
  Activity,
  ShieldCheck,
} from "lucide-react";

const menuItems = [
  { id: "overview", label: "Overview", icon: LayoutDashboard },
  { id: "cities", label: "City Analysis", icon: Building2 },
  { id: "pollutants", label: "Pollutant Analysis", icon: FlaskConical },
  { id: "historical", label: "Historical Trends", icon: TrendingUp },
  { id: "stations", label: "Monitoring Stations", icon: MapPin },
  { id: "daily", label: "Daily Pollution Analysis", icon: Activity },
  { id: "quality", label: "Data Quality Analysis", icon: ShieldCheck },
];

export default function Sidebar({ page, setPage, health }) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-icon">
          <Wind size={25} />
        </div>

        <div>
          <h2>AQI360</h2>
          <span>Air Quality Analytics</span>
        </div>
      </div>

      <p className="nav-label">MAIN MENU</p>

      <nav className="navigation">
        {menuItems.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            className={`nav-item ${page === id ? "active" : ""}`}
            onClick={() => setPage(id)}
          >
            <Icon size={19} />
            <span>{label}</span>
          </button>
        ))}
      </nav>

      <div className="sidebar-bottom">
        <div className="system-status">
          <span
            className={`status-dot ${
              health?.status === "healthy" ? "" : "offline"
            }`}
          />

          <div>
            <strong>
              {health?.status === "healthy"
                ? "System Online"
                : "System Offline"}
            </strong>

            <small>Database connection status</small>
          </div>
        </div>

        <p>AQI360 Analytics © 2026</p>
      </div>
    </aside>
  );
}

