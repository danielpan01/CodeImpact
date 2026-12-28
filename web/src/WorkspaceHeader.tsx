import { Icon } from "./Icon";
import type { useTheme } from "./theme";

export function WorkspaceHeader({
  theme,
  toggleTheme,
  comparison = false,
  recorded = false,
  accessRequired = false,
}: ReturnType<typeof useTheme> & {
  comparison?: boolean;
  recorded?: boolean;
  accessRequired?: boolean;
}) {
  return (
    <header className="topbar">
      <a
        className="brand"
        href={recorded ? "./" : "/"}
        aria-label="CodeImpact home"
      >
        <span className="brand-mark">
          <Icon name="impact" />
        </span>
        <span>
          Code<span className="brand-emphasis">Impact</span>
        </span>
      </a>
      <span className="nav-context">
        {recorded
          ? "Recorded analysis"
          : comparison
            ? "Offline comparison"
            : "Developer workspace"}
      </span>
      <div className="top-actions">
        <span className="local-status">
          <i />{" "}
          {recorded
            ? "Live analysis is available in the local app"
            : comparison
              ? "Read-only"
              : accessRequired
                ? "Pilot service"
                : "Local analysis"}
        </span>
        <button
          className="theme-toggle"
          aria-label={`Switch to ${theme === "light" ? "dark" : "light"} theme`}
          title="Switch light or dark appearance"
          onClick={toggleTheme}
        >
          <Icon name={theme === "light" ? "moon" : "sun"} />
          <span>{theme === "light" ? "Dark" : "Light"}</span>
        </button>
        {recorded ? null : comparison ? (
          <a href="/">
            {" "}
            <Icon name="back" /> Dashboard
          </a>
        ) : (
          <a
            href="/docs"
            target="_blank"
            rel="noreferrer"
            aria-label="API reference"
          >
            <span className="top-link-label">API reference</span>{" "}
            <Icon name="external" />
          </a>
        )}
      </div>
    </header>
  );
}
