// Collect the recipient and amount, then show the API result.
import { usd } from '../money';
import '../CSS/TransferForm.css';

export default function TransferForm({
  recipients, recipient, amount, onRecipientChange, onAmountChange,
  onSubmit, loading, saving, error, created,
}) {
  return (
    <section className="dashboard-panel transfer-form" aria-labelledby="form-title">
      <div className="send-mark" aria-hidden="true">↗</div>
      <h2 id="form-title">New transfer</h2>
      <form onSubmit={onSubmit}>
        <label htmlFor="recipient">Send to</label>
        <select id="recipient" value={recipient} required disabled={loading || saving}
          onChange={(event) => onRecipientChange(event.target.value)}>
          {!recipients.length && <option value="">{loading ? 'Loading recipients…' : 'No saved recipients'}</option>}
          {recipients.map(({ id, fullName }) => <option key={id} value={id}>{fullName}</option>)}
        </select>

        <label htmlFor="amount">Amount</label>
        <div className="amount-field">
          <span aria-hidden="true">$</span>
          <input id="amount" type="number" min="10" max="1000" step="0.01" required
            placeholder="0.00" value={amount} disabled={saving} aria-describedby="fee-rule"
            onChange={(event) => onAmountChange(event.target.value)} />
          <span>USD</span>
        </div>
        <p id="fee-rule" className="fee-rule">Send $10 to $1,000. The fee is 3%, with a $2 minimum.</p>
        <button className="send-button" type="submit" disabled={loading || saving || !recipient}>
          {saving ? 'Creating transfer…' : 'Create transfer'} <span aria-hidden="true">→</span>
        </button>
      </form>
      {error && <p className="notice notice-error" role="alert">{error}</p>}
      {created && <p className="notice notice-success" role="status">
        Transfer #{created.id} created. Fee {usd.format(created.fee)} · Total {usd.format(created.total)}.
      </p>}
    </section>
  );
}
