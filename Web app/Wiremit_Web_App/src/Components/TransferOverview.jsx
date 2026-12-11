// Summarize transfer counts and saved recipients for the selected customer.
import '../CSS/TransferOverview.css';

export default function TransferOverview({ transfers, recipientCount, unavailable }) {
  const pending = transfers.filter((transfer) => transfer.status === 'PENDING').length;
  return (
    <dl className="transfer-overview" aria-label="Customer activity">
      <div><dt>Total transfers</dt><dd>{unavailable ? '—' : transfers.length}</dd></div>
      <div><dt>Pending transfers</dt><dd>{unavailable ? '—' : pending}</dd></div>
      <div><dt>Saved recipients</dt><dd>{unavailable ? '—' : recipientCount}</dd></div>
    </dl>
  );
}
