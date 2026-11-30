-- Données de démonstration (base locale uniquement). Rejouées par `npm run db:reset`.
-- Compte de démo : identifiants de test, repris dans web/.env.example (DEMO_USER_EMAIL / DEMO_USER_PASSWORD).
-- Le site s'y connecte automatiquement : il n'y a pas d'écran de connexion.
-- Portefeuille fictif : aucune donnée personnelle.

-- 1. Utilisateur de démo -----------------------------------------------------
insert into auth.users (
  id, instance_id, aud, role, email, encrypted_password, email_confirmed_at,
  raw_app_meta_data, raw_user_meta_data, created_at, updated_at,
  confirmation_token, email_change, email_change_token_new, recovery_token
) values (
  '11111111-1111-4111-8111-111111111111',
  '00000000-0000-0000-0000-000000000000',
  'authenticated', 'authenticated',
  'demo@worthy.local',
  extensions.crypt('worthy-demo-2026', extensions.gen_salt('bf')),
  now(),
  '{"provider": "email", "providers": ["email"]}', '{}',
  now(), now(), '', '', '', ''
);

insert into auth.identities (
  id, user_id, provider_id, identity_data, provider, last_sign_in_at, created_at, updated_at
) values (
  '11111111-1111-4111-8111-111111111112',
  '11111111-1111-4111-8111-111111111111',
  '11111111-1111-4111-8111-111111111111',
  '{"sub": "11111111-1111-4111-8111-111111111111", "email": "demo@worthy.local", "email_verified": true}',
  'email', now(), now(), now()
);

-- Le profil est créé par le trigger on_auth_user_created ; on le complète.
update public.profiles set full_name = 'Compte de démo'
where id = '11111111-1111-4111-8111-111111111111';

-- 2. Comptes-titres -----------------------------------------------------------
insert into public.accounts (id, user_id, name, kind) values
  ('22222222-2222-4222-8222-000000000001', '11111111-1111-4111-8111-111111111111', 'PEA',           'pea'),
  ('22222222-2222-4222-8222-000000000002', '11111111-1111-4111-8111-111111111111', 'Compte-titres', 'cto');

-- 3. Ordres passés (prix d'achat fictifs) --------------------------------------
insert into public.orders (user_id, account_id, symbol, side, quantity, unit_price, fees, origin, executed_at) values
  ('11111111-1111-4111-8111-111111111111', '22222222-2222-4222-8222-000000000001', 'CW8.PA',  'achat',   6, 545.00, 1.50, 'demo', '2025-03-10 10:00+01'),
  ('11111111-1111-4111-8111-111111111111', '22222222-2222-4222-8222-000000000001', 'CW8.PA',  'achat',   6, 610.00, 1.50, 'demo', '2025-11-05 10:00+01'),
  ('11111111-1111-4111-8111-111111111111', '22222222-2222-4222-8222-000000000001', 'ESE.PA',  'achat', 100,  26.80, 2.00, 'demo', '2025-04-02 10:00+02'),
  ('11111111-1111-4111-8111-111111111111', '22222222-2222-4222-8222-000000000001', 'ESE.PA',  'achat',  50,  30.10, 1.00, 'demo', '2026-02-14 10:00+01'),
  ('11111111-1111-4111-8111-111111111111', '22222222-2222-4222-8222-000000000002', 'AI.PA',   'achat',  10, 168.00, 4.90, 'demo', '2025-06-20 10:00+02'),
  ('11111111-1111-4111-8111-111111111111', '22222222-2222-4222-8222-000000000002', 'EUNL.DE', 'achat',  15, 112.40, 3.50, 'demo', '2025-09-12 10:00+02');

-- 4. Épargne non cotée -------------------------------------------------------
insert into public.savings (user_id, product, label, amount) values
  ('11111111-1111-4111-8111-111111111111', 'livret_a',      'Livret A',                    8000),
  ('11111111-1111-4111-8111-111111111111', 'ldds',          'LDDS',                        3500),
  ('11111111-1111-4111-8111-111111111111', 'assurance_vie', 'Assurance vie (fonds euros)', 15000);
