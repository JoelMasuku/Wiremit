// Coordinate the selected customer, transfer form, and history.
import { useEffect, useState } from 'react';
import axios from 'axios';
import { request } from './api/transfers';
import WorkspaceHeader from './Components/WorkspaceHeader';
import CustomerSelector from './Components/CustomerSelector';
import TransferOverview from './Components/TransferOverview';
import TransferForm from './Components/TransferForm';
import TransferHistory from './Components/TransferHistory';
import './CSS/App.css';

export default function App() {
  const [customerInput, setCustomerInput] = useState('1');
  const [customer, setCustomer] = useState('1');
  const [recipients, setRecipients] = useState([]);
  const [recipient, setRecipient] = useState('');
  const [amount, setAmount] = useState('');
  const [transfers, setTransfers] = useState([]);
  const [status, setStatus] = useState('');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [loadError, setLoadError] = useState('');
  const [formError, setFormError] = useState('');
  const [created, setCreated] = useState(null);
  const [revision, setRevision] = useState(0);

  useEffect(() => {
    // Cancel the old request when the selected customer changes.
    const controller = new AbortController();
    const options = { signal: controller.signal };
    setLoading(true);
    setLoadError('');
    setRecipients([]);
    setTransfers([]);
    Promise.all([
      request('/customers/' + customer + '/recipients', options),
      request('/customers/' + customer + '/transfers', options),
    ]).then(([savedRecipients, history]) => {
      if (controller.signal.aborted) return;
      setRecipients(savedRecipients);
      setRecipient(savedRecipients[0] ? String(savedRecipients[0].id) : '');
      setTransfers(history);
    }).catch((error) => {
      if (!axios.isCancel(error)) setLoadError(error.message);
    }).finally(() => {
      if (!controller.signal.aborted) setLoading(false);
    });
    return () => controller.abort();
  }, [customer, revision]);

  function loadCustomer(event) {
    event.preventDefault();
    setCreated(null);
    setFormError('');
    setCustomer(customerInput.trim());
    setRevision((previous) => previous + 1);
  }

  async function createTransfer(event) {
    event.preventDefault();
    setSaving(true);
    setFormError('');
    setCreated(null);
    try {
      const transfer = await request('/transfers', {
        method: 'POST',
        data: { customerId: customer, recipientId: recipient, amount },
      });
      setCreated(transfer);
      setTransfers((history) => [transfer, ...history]);
      setStatus('');
      setAmount('');
    } catch (error) {
      setFormError(error.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <>
      <WorkspaceHeader />
      <main className="page-width dashboard">
        <section className="dashboard-intro" aria-labelledby="page-title">
          <h1 id="page-title">Transfers</h1>
          <p>Send USD to saved recipients and track each transfer.</p>
        </section>

        <CustomerSelector value={customerInput} onChange={setCustomerInput}
          onSubmit={loadCustomer} disabled={saving} />
        {loadError && <p className="notice notice-error" role="alert">{loadError}</p>}
        <TransferOverview transfers={transfers} recipientCount={recipients.length}
          unavailable={loading || Boolean(loadError)} />

        <div className="transfer-workspace">
          <TransferForm recipients={recipients} recipient={recipient} amount={amount}
            onRecipientChange={setRecipient} onAmountChange={setAmount}
            onSubmit={createTransfer} loading={loading} saving={saving}
            error={formError} created={created} />
          <TransferHistory key={revision + ':' + (created?.id ?? '')} transfers={transfers} recipients={recipients}
            status={status} onStatusChange={setStatus} loading={loading} unavailable={Boolean(loadError)} />
        </div>
      </main>
    </>
  );
}
