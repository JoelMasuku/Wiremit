# Wiremit Transfers

A small USD transfer service built with Django REST Framework and PostgreSQL. I focused on the backend because it matches my experience with DRF and PostgreSQL and lets me demonstrate input validation, database constraints, and automated API tests.

The Django REST Framework API lives in `backend/` and has three Django apps: `customers`, `recipients`, and `transfers`. The PostgreSQL schema, seed, and reporting scripts live in `database/`.

## Run with Docker

Start Docker Desktop, then run:

```sh
docker compose up --build --wait
```

Compose waits for PostgreSQL, applies the Django migration that runs `database/schema.sql`, and loads fictional records from `database/sample_data.sql` if the customers table is empty. The database persists across restarts. The default credentials are for local development. To override them before the first start, copy `.env.example` to `.env` and edit it. Keep `.env` private.

If port 8000 is already in use, set `WIREMIT_PORT` in `.env` or in your shell before running Compose. Use that port in the API URLs below.

Check the service and look up demo customer and recipient IDs:

```sh
curl http://localhost:8000/health
docker compose exec db psql -U wiremit -d wiremit -c "SELECT id, customer_id, full_name FROM recipients ORDER BY id"
```

On Windows PowerShell, use `curl.exe` for the health command. If you override the Compose database name or user, update the `psql` arguments to match. From PowerShell you can create a transfer with the following command. Substitute the IDs shown by the lookup.

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8000/transfers -ContentType application/json -Body '{"customerId":1,"recipientId":1,"amount":"100.50"}'
```

Run the three reports in `database/queries.sql` from PowerShell:

```sh
Get-Content -Raw database/queries.sql | docker compose exec -T db psql -v ON_ERROR_STOP=1 -U wiremit -d wiremit
```

## API

| Method and path | Behavior |
| --- | --- |
| `GET /health` | Returns 200 when PostgreSQL responds and 503 when it is unavailable. |
| `POST /transfers` | Accepts `customerId`, `recipientId`, and `amount`. Returns a new PENDING transfer with 201, or field errors with 400. |
| `GET /transfers/{id}` | Returns the transfer or 404. |
| `PATCH /transfers/{id}/cancel` | Returns the cancelled transfer, 404 for a missing transfer, or 409 when its status is PAID, FAILED, or CANCELLED. |
| `GET /customers/{id}/transfers` | Returns newest first. Accepts an optional `?status=PENDING` filter. Returns 400 for an invalid filter and 404 for an unknown customer. |
| `GET /customers/{id}/recipients` | Lists the customer's saved recipient IDs and names, or returns 404 for an unknown customer. |

## Run directly on Windows

To activate an existing virtual environment in Command Prompt, open `backend` and run `.venv\Scripts\activate.bat`. The leading dot is part of the folder name. The PowerShell commands below use the virtual environment's Python directly.

With PostgreSQL already running, create an empty database and ensure your PostgreSQL user owns it. In PowerShell:

```powershell
python -m venv backend/.venv
backend/.venv/Scripts/python -m pip install -r backend/requirements.txt
$env:POSTGRES_DB = 'wiremit'
$env:POSTGRES_USER = 'wiremit'
$env:POSTGRES_HOST = '127.0.0.1'
$env:POSTGRES_PORT = '5432'
$env:POSTGRES_PASSWORD = [System.Net.NetworkCredential]::new('', (Read-Host 'PostgreSQL password' -AsSecureString)).Password
backend/.venv/Scripts/python backend/manage.py migrate
backend/.venv/Scripts/python backend/manage.py seed_demo
backend/.venv/Scripts/python backend/manage.py runserver
```

### Use the existing pgAdmin demo database

If you already ran this project's schema and seed in pgAdmin, open PowerShell in the repository root. Use the PostgreSQL role that owns the database. The example uses the role `postgres`. Enter the same PostgreSQL password you used to connect that role in pgAdmin.

```powershell
$env:POSTGRES_DB = 'wiremit'
$env:POSTGRES_USER = 'postgres'
$env:POSTGRES_HOST = '127.0.0.1'
$env:POSTGRES_PORT = '5432'
$env:POSTGRES_PASSWORD = [System.Net.NetworkCredential]::new('', (Read-Host 'PostgreSQL password' -AsSecureString)).Password
backend/.venv/Scripts/python backend/manage.py migrate transfers 0001 --fake
if ($LASTEXITCODE -eq 0) { backend/.venv/Scripts/python backend/manage.py runserver }
```

The migration command records the schema already installed through pgAdmin. Run it once for that database. Open `http://127.0.0.1:8000/health` to verify the connection.

## Tests

With Compose running:

```sh
docker compose exec api python manage.py test
```

For a local Python setup, install `backend/requirements.txt`, set `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, and `POSTGRES_PORT` in your shell as needed, and run `python backend/manage.py test transfers`. The PostgreSQL test user needs permission to create a test database. On each push, GitHub Actions runs the suite against PostgreSQL and checks that Compose can start the API and serve the demo data.

## Assumptions and next steps

- The USD bounds are inclusive. Amounts have at most two decimal places. Fees are rounded to the nearest cent, with half cents rounded up. Money is returned as decimal strings.
- Monthly totals count every recorded status in the current UTC calendar month and show zero for customers with no activity. A customer with any transfer record counts as having sent a transfer for the third report.
- The migration applies the handwritten schema so PostgreSQL enforces recipient ownership through a composite foreign key. The Django models map to the SQL tables. Fee and total are stored so recorded values survive future changes to pricing.
- The take-home covers all four required tasks. This local demo accepts a customer ID in the request. Next I would add authentication and customer-scoped authorization, idempotency for transfer creation, and an audit trail for status changes.

## Optional React web app

Start Django first. This app defaults to the Docker API on port 8002. From the repository root in PowerShell, start Docker with this port if needed:

```powershell
$env:WIREMIT_PORT = '8002'
docker compose up --build --wait
```

The frontend uses React with Vite and the Vite React plugin. The main component is in `Web app/Wiremit_Web_App/src/App.jsx` and `Web app/Wiremit_Web_App/src/main.jsx` mounts it. The dashboard components are in `src/Components` and their styles are in `src/CSS`. In a separate terminal, run:

```powershell
cd 'Web app/Wiremit_Web_App'
npm ci
npm run dev
```

Open `http://127.0.0.1:5173`. Select a saved recipient for demo customer 1, enter a USD amount, and create a transfer. The API returns the fee, total, and initial status, and the page adds the transfer to the history. Choose a different demo customer by ID or filter the current history by status.

If Django is running directly on Windows at port 8001, set `$env:WIREMIT_API_TARGET = 'http://127.0.0.1:8001'` before running `npm run dev`. The Vite proxy forwards API requests to that address. Run `npm run build` to build the frontend assets.

## Shortlisted interview demo

Use a fresh Compose project and follow the Docker startup steps. In PowerShell from the repository root:

```powershell
$env:WIREMIT_PORT = '8003'
docker compose -p wiremit-demo up --build --wait
$api = 'http://127.0.0.1:8003'
Invoke-RestMethod "$api/health"
$recipient = (Invoke-RestMethod "$api/customers/1/recipients")[0].id
$body = @{ customerId = 1; recipientId = $recipient; amount = '100.50' }
$transfer = Invoke-RestMethod "$api/transfers" -Method Post -ContentType 'application/json' -Body ($body | ConvertTo-Json)
$transfer

$body.amount = '9.99'
try {
    Invoke-RestMethod "$api/transfers" -Method Post -ContentType 'application/json' -Body ($body | ConvertTo-Json)
} catch {
    $_.ErrorDetails.Message
}

Invoke-RestMethod "$api/transfers/$($transfer.id)/cancel" -Method Patch
Get-Content -Raw database/queries.sql | docker compose -p wiremit-demo exec -T db psql -v ON_ERROR_STOP=1 -U wiremit -d wiremit
```

A $100.50 transfer returns a $3.02 fee and $103.52 total. The $9.99 request returns 400. Cancelling the pending transfer returns `CANCELLED`. The three reports show overdue pending transfers, UTC monthly totals, and customers with no transfers.

One design decision to explain is the composite foreign key. It enforces recipient ownership even for a direct database write. One improvement to discuss is adding authenticated customer-scoped access.
