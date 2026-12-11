// Show the Wiremit workspace header.
import '../CSS/WorkspaceHeader.css';

export default function WorkspaceHeader() {
  return (
    <header className="workspace-header">
      <div className="page-width header-content">
        <div className="brand"><span className="brand-icon" aria-hidden="true">↗</span> wiremit</div>
        <span className="header-label">USD transfer workspace</span>
      </div>
    </header>
  );
}
