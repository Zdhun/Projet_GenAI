-- Portefeuille fictif de l'assistant Worthy : le terrain de l'agent (niveau 2).
-- L'agent le lit, et y passe des ordres (action irréversible) après confirmation de l'utilisateur.
-- Les cours viennent du fichier figé data/marche/cours.json, pas de la base.

-- Profil, créé automatiquement pour chaque utilisateur (ici : le seul compte de démo)
create table public.profiles (
  id uuid primary key references auth.users on delete cascade,
  email text not null,
  full_name text,
  created_at timestamptz not null default now()
);

-- Comptes-titres : PEA ou compte-titres ordinaire
create table public.accounts (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users on delete cascade,
  name text not null,
  kind text not null check (kind in ('pea', 'cto')),
  created_at timestamptz not null default now()
);

-- Ordres exécutés. Les positions se déduisent des ordres (quantité, prix de revient moyen).
create table public.orders (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users on delete cascade,
  account_id uuid not null references public.accounts on delete cascade,
  symbol text not null,
  side text not null check (side in ('achat', 'vente')),
  quantity numeric not null check (quantity > 0),
  unit_price numeric not null check (unit_price > 0),
  fees numeric not null default 0 check (fees >= 0),
  origin text not null default 'manuel' check (origin in ('demo', 'manuel', 'agent')),
  executed_at timestamptz not null default now()
);
create index orders_account_id_idx on public.orders (account_id);
create index orders_user_id_idx on public.orders (user_id);

-- Épargne non cotée : livrets, fonds euros d'assurance vie…
create table public.savings (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users on delete cascade,
  product text not null check (product in ('livret_a', 'ldds', 'lep', 'livret_jeune', 'pel', 'cel', 'assurance_vie', 'autre')),
  label text not null,
  amount numeric not null check (amount >= 0),
  created_at timestamptz not null default now()
);

-- Chacun ne voit et ne modifie que ses lignes
alter table public.profiles enable row level security;
create policy "Profil personnel" on public.profiles for all using (auth.uid() = id) with check (auth.uid() = id);

alter table public.accounts enable row level security;
create policy "Comptes personnels" on public.accounts for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

alter table public.orders enable row level security;
create policy "Ordres personnels" on public.orders for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

alter table public.savings enable row level security;
create policy "Épargne personnelle" on public.savings for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

create or replace function public.handle_new_user()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  insert into public.profiles (id, email) values (new.id, new.email)
  on conflict (id) do nothing;
  return new;
end;
$$;

create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function public.handle_new_user();
