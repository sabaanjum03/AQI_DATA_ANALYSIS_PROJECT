
export default function StatCard({
  title,
  value,
  description,
  icon: Icon,
  color = "blue",
}) {
  return (
    <div className="stat-card">
      <div className={`stat-icon ${color}`}>
        <Icon size={23} />
      </div>

      <p className="stat-title">{title}</p>

      <h3>{value ?? "—"}</h3>

      <span className="stat-description">
        {description}
      </span>
    </div>
  );
}
