// Let reviewers switch between fictional customers by ID.
import '../CSS/CustomerSelector.css';

export default function CustomerSelector({ value, onChange, onSubmit, disabled }) {
  return (
    <form className="customer-selector d-flex flex-wrap" onSubmit={onSubmit}>
      <div className="customer-field">
        <label htmlFor="customer">Demo customer ID</label>
        <input id="customer" inputMode="numeric" pattern="[1-9][0-9]*" required
          value={value} onChange={(event) => onChange(event.target.value)} />
      </div>
      <button type="submit" className="secondary-button" disabled={disabled}>Load customer</button>
    </form>
  );
}
