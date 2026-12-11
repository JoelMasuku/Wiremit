// Show the selected customer's transfers with filtering and four-row pages.
import { useState } from 'react';
import { usd } from '../money';
import '../CSS/TransferHistory.css';

const pageSize = 4;
const statuses = ['PENDING', 'PAID', 'FAILED', 'CANCELLED'];
const date = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' });

export default function TransferHistory({ transfers, recipients, status, onStatusChange, loading, unavailable }) {
  const [page, setPage] = useState(1);
  const names = Object.fromEntries(recipients.map(({ id, fullName }) => [id, fullName]));
  const visible = status ? transfers.filter((transfer) => transfer.status === status) : transfers;
  const pageCount = Math.max(1, Math.ceil(visible.length / pageSize));
  // Keep the selected page in bounds if the result count shrinks.
  const currentPage = Math.min(page, pageCount);
  const start = (currentPage - 1) * pageSize;
  const rows = visible.slice(start, start + pageSize);

  function changeStatus(event) {
    onStatusChange(event.target.value);
    setPage(1);
  }


  return (
    <section className="dashboard-panel transfer-history" aria-labelledby="history-title">
      <div className="history-heading">
        <div>
          <h2 id="history-title">Transfer history</h2>
          {!loading && !unavailable && <p>{visible.length} {visible.length === 1 ? 'transfer' : 'transfers'}</p>}
        </div>
        <label className="history-filter">Status
          <select value={status} onChange={changeStatus}>
            <option value="">All statuses</option>
            {statuses.map((value) => <option key={value} value={value}>{value}</option>)}
          </select>
        </label>
      </div>

      {loading && <p className="history-empty" role="status">Loading transfers…</p>}
      {unavailable && <p className="history-empty">Transfer history is unavailable.</p>}
      {!loading && !unavailable && (visible.length ? (
        <div className="history-table-wrap" role="region" aria-label="Transfer history table" tabIndex={0}>
          <table className="history-table">
            <thead><tr><th scope="col">Recipient</th><th scope="col">Amount</th>
              <th scope="col">Fee</th><th scope="col">Total</th><th scope="col">Status</th></tr></thead>
            <tbody>{rows.map((transfer) => {
              const name = names[transfer.recipientId] ?? 'Recipient #' + transfer.recipientId;
              const initials = name.split(' ').slice(0, 2).map((word) => word[0]).join('');
              return (
                <tr key={transfer.id}>
                  <td><div className="history-person">
                    <span className="person-initials" aria-hidden="true">{initials}</span>
                    <div><strong>{name}</strong><small>{date.format(new Date(transfer.createdAt))}</small></div>
                  </div></td>
                  <td>{usd.format(transfer.amount)}</td>
                  <td>{usd.format(transfer.fee)}</td>
                  <td className="history-total">{usd.format(transfer.total)}</td>
                  <td><span className={'transfer-status ' + transfer.status.toLowerCase()}>{transfer.status}</span></td>
                </tr>
              );
            })}</tbody>
          </table>
        </div>
      ) : <p className="history-empty">{status ? 'No transfers match this filter.' : 'No transfers for this customer.'}</p>)}
      {!loading && !unavailable && pageCount > 1 && (
        <nav className="history-pagination" aria-label="Transfer history pagination">
          <span aria-live="polite">Showing {start + 1}–{start + rows.length} of {visible.length}</span>
          <div className="history-page-buttons">
            <button type="button" disabled={currentPage === 1}
              onClick={() => setPage(currentPage - 1)}>Previous</button>
            <button type="button" disabled={currentPage === pageCount}
              onClick={() => setPage(currentPage + 1)}>Next</button>
          </div>
        </nav>
      )}
    </section>
  );
}
