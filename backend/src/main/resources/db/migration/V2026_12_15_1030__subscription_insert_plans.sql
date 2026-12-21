-- The three plans. Prices and limits are PLACEHOLDERS until the business decides them.
INSERT INTO plans (code, name, description, monthly_price_cents, max_users) VALUES
    ('STARTER',      'Starter',      'Für kleine Bildungsträger',   4900,  10),
    ('PROFESSIONAL', 'Professional', 'Für wachsende Bildungsträger', 14900, 50),
    ('ENTERPRISE',   'Enterprise',   'Individuelles Angebot',        NULL,  NULL);
