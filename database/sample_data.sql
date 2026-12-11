-- Demo data for a fresh database. Identity columns generate the IDs.
-- Add three fictional Zimbabwean customers.
INSERT INTO customers (full_name, email) VALUES
    ('Tariro Moyo', 'customer-a@example.test'),
    ('Nkosilathi Ncube', 'customer-b@example.test'),
    ('Rutendo Chikowore', 'customer-c@example.test');

-- Attach four saved recipients to the demo customers.
INSERT INTO recipients (customer_id, full_name)
SELECT customers.id, demo.full_name
FROM (VALUES
    ('customer-a@example.test', 'Kudakwashe Dube'),
    ('customer-a@example.test', 'Ruvimbo Chiweshe'),
    ('customer-b@example.test', 'Sibongile Ndlovu'),
    ('customer-c@example.test', 'Nyasha Mukombwe')
) AS demo(email, full_name)
JOIN customers ON customers.email = demo.email;

-- Create ten example transfers with different statuses and dates.
INSERT INTO transfers (customer_id, recipient_id, amount, fee, total, status, created_at)
SELECT recipients.customer_id, recipients.id, demo.amount, demo.fee,
       demo.amount + demo.fee, demo.status, now() - demo.age
FROM (VALUES
    ('Kudakwashe Dube', 10.00, 2.00, 'PENDING', interval '2 hours'),
    ('Ruvimbo Chiweshe', 50.00, 2.00, 'PENDING', interval '20 minutes'),
    ('Kudakwashe Dube', 100.00, 3.00, 'PAID', interval '1 day'),
    ('Ruvimbo Chiweshe', 200.00, 6.00, 'FAILED', interval '3 days'),
    ('Kudakwashe Dube', 66.67, 2.00, 'CANCELLED', interval '5 days'),
    ('Ruvimbo Chiweshe', 40.00, 2.00, 'PAID', interval '40 days'),
    ('Sibongile Ndlovu', 1000.00, 30.00, 'PAID', interval '10 minutes'),
    ('Sibongile Ndlovu', 80.00, 2.40, 'PENDING', interval '4 hours'),
    ('Sibongile Ndlovu', 15.00, 2.00, 'FAILED', interval '7 days'),
    ('Sibongile Ndlovu', 95.00, 2.85, 'CANCELLED', interval '35 days')
) AS demo(full_name, amount, fee, status, age)
JOIN recipients ON recipients.full_name = demo.full_name;
