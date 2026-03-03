import { NavLink } from "react-router-dom";

const navItems = [
  { label: "Dashboard", to: "/" },
  { label: "Ingestion", to: "/ingestion" },
  { label: "Research", to: "/research" },
  { label: "Scoring", to: "/scoring" },
  { label: "CAM", to: "/cam" },
];

export default function Header({ variant = "primary" }) {
  const isPrimary = variant === "primary";

  const wrapperClasses = isPrimary
    ? "bg-primary text-white"
    : "bg-white text-text-primary border-b border-border-light";

  const searchBgClasses = isPrimary
    ? "bg-white/15 text-white placeholder-white/60 focus:bg-white/25"
    : "bg-background-light text-text-primary placeholder-text-secondary border border-border-light focus:border-accent";

  const searchIconColor = isPrimary ? "text-white/60" : "text-text-secondary";

  const iconBtnClasses = isPrimary
    ? "text-white/80 hover:text-white hover:bg-white/10"
    : "text-text-secondary hover:text-text-primary hover:bg-background-light";

  const navLinkBase = isPrimary
    ? "text-white/70 hover:text-white"
    : "text-text-secondary hover:text-text-primary";

  const navLinkActive = isPrimary
    ? "!text-white font-semibold border-b-2 border-white"
    : "!text-accent font-semibold border-b-2 border-accent";

  return (
    <header className={`${wrapperClasses} h-14 flex items-center px-5 shrink-0`}>
      {/* Logo + Brand */}
      <NavLink to="/" className="flex items-center gap-2 mr-8 no-underline text-inherit">
        <svg
          width="28"
          height="28"
          viewBox="0 0 28 28"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
          className="shrink-0"
        >
          <path
            d="M14 0L16.47 9.03L24.25 3.75L19.97 11.53L28 14L19.97 16.47L24.25 24.25L16.47 18.97L14 28L11.53 18.97L3.75 24.25L8.03 16.47L0 14L8.03 11.53L3.75 3.75L11.53 8.03L14 0Z"
            fill={isPrimary ? "#FFFFFF" : "#328CC1"}
          />
        </svg>
        <span className="text-base font-bold tracking-tight whitespace-nowrap">
          IntelliCredit
        </span>
      </NavLink>

      {/* Search Bar */}
      <div className="relative w-64 mr-6">
        <span
          className={`material-symbols-outlined absolute left-2.5 top-1/2 -translate-y-1/2 text-lg ${searchIconColor} pointer-events-none`}
        >
          search
        </span>
        <input
          type="text"
          placeholder="Search..."
          className={`w-full h-8 pl-9 pr-3 rounded-md text-sm outline-none transition-colors ${searchBgClasses}`}
        />
      </div>

      {/* Navigation Links */}
      <nav className="flex items-center gap-1 mr-auto h-full">
        {navItems.map(({ label, to }) => (
          <NavLink
            key={to}
            to={to}
            end={to === "/"}
            className={({ isActive }) =>
              `px-3 h-full flex items-center text-sm font-medium transition-colors no-underline ${
                isActive ? navLinkActive : navLinkBase
              }`
            }
          >
            {label}
          </NavLink>
        ))}
      </nav>

      {/* Notification Button */}
      <button
        type="button"
        className={`relative w-9 h-9 flex items-center justify-center rounded-full transition-colors cursor-pointer bg-transparent border-none ${iconBtnClasses}`}
        aria-label="Notifications"
      >
        <span className="material-symbols-outlined text-xl">notifications</span>
      </button>

      {/* Settings Button */}
      <button
        type="button"
        className={`w-9 h-9 flex items-center justify-center rounded-full transition-colors cursor-pointer bg-transparent border-none ml-1 ${iconBtnClasses}`}
        aria-label="Settings"
      >
        <span className="material-symbols-outlined text-xl">settings</span>
      </button>

      {/* Profile Avatar */}
      <div
        className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-semibold ml-3 shrink-0 ${
          isPrimary
            ? "bg-white/20 text-white"
            : "bg-accent/15 text-accent"
        }`}
      >
        JD
      </div>
    </header>
  );
}
