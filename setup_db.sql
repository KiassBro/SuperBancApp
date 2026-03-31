-- ══════════════════════════════════════════════════════════════
--  setup_db.sql
--  Script SQL à exécuter UNE SEULE FOIS dans PostgreSQL
--  pour créer toutes les tables, triggers et données de démo.
--
--  Commande :
--    psql -U postgres -d banque_db -f setup_db.sql
-- ══════════════════════════════════════════════════════════════


-- ──────────────────────────────────────────────────────────────
--  1. TABLES
-- ──────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS client (
    n_compte    VARCHAR(20)   PRIMARY KEY,
    nomclient   VARCHAR(100)  NOT NULL,
    solde       NUMERIC(15,2) NOT NULL DEFAULT 0.00
);

CREATE TABLE IF NOT EXISTS virement (
    n_virement      SERIAL        PRIMARY KEY,
    type_action     VARCHAR(20)   NOT NULL
                        CHECK (type_action IN ('virement','depot','retrait','suppression','modification')),
    date_virement   TIMESTAMP     NOT NULL DEFAULT NOW(),
    n_compte        VARCHAR(20)   NOT NULL REFERENCES client(n_compte),
    n_compte_dest   VARCHAR(20),
    montant_ancien  NUMERIC(15,2) DEFAULT 0,
    montant_nouv    NUMERIC(15,2) DEFAULT 0
);

CREATE TABLE IF NOT EXISTS audit_virement (
    id_audit        SERIAL        PRIMARY KEY,
    type_action     VARCHAR(20)   NOT NULL,
    date_operation  TIMESTAMP     NOT NULL DEFAULT NOW(),
    n_compte        VARCHAR(20),
    n_virement      INTEGER,
    montant_ancien  NUMERIC(15,2),
    montant_nouv    NUMERIC(15,2),
    utilisateur     VARCHAR(50)   DEFAULT 'SYSTEM'
);

CREATE TABLE IF NOT EXISTS utilisateur (
    id_user      SERIAL       PRIMARY KEY,
    login        VARCHAR(50)  UNIQUE NOT NULL,
    password     VARCHAR(64)  NOT NULL,
    role         VARCHAR(10)  NOT NULL CHECK (role IN ('admin','client')),
    n_compte     VARCHAR(20)  REFERENCES client(n_compte),
    nom_affiche  VARCHAR(100) NOT NULL
);


-- ──────────────────────────────────────────────────────────────
--  2. TRIGGERS
-- ──────────────────────────────────────────────────────────────

-- Trigger 1 : AFTER INSERT sur virement → audit
CREATE OR REPLACE FUNCTION fn_audit_insert_virement()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO audit_virement
        (type_action, date_operation, n_compte, n_virement, montant_ancien, montant_nouv)
    VALUES
        (NEW.type_action, NOW(), NEW.n_compte, NEW.n_virement, NEW.montant_ancien, NEW.montant_nouv);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_audit_insert ON virement;
CREATE TRIGGER trg_audit_insert
    AFTER INSERT ON virement
    FOR EACH ROW EXECUTE FUNCTION fn_audit_insert_virement();


-- Trigger 2 : AFTER UPDATE sur virement → audit
CREATE OR REPLACE FUNCTION fn_audit_update_virement()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO audit_virement
        (type_action, date_operation, n_compte, n_virement, montant_ancien, montant_nouv)
    VALUES
        ('modification', NOW(), NEW.n_compte, NEW.n_virement, OLD.montant_nouv, NEW.montant_nouv);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_audit_update ON virement;
CREATE TRIGGER trg_audit_update
    AFTER UPDATE ON virement
    FOR EACH ROW EXECUTE FUNCTION fn_audit_update_virement();


-- Trigger 3 : AFTER DELETE sur virement → audit
CREATE OR REPLACE FUNCTION fn_audit_delete_virement()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO audit_virement
        (type_action, date_operation, n_compte, n_virement, montant_ancien, montant_nouv)
    VALUES
        ('suppression', NOW(), OLD.n_compte, OLD.n_virement, OLD.montant_ancien, OLD.montant_nouv);
    RETURN OLD;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_audit_delete ON virement;
CREATE TRIGGER trg_audit_delete
    AFTER DELETE ON virement
    FOR EACH ROW EXECUTE FUNCTION fn_audit_delete_virement();


-- Trigger 4 : AFTER INSERT → mise à jour des soldes
--   Virement : source -= montant  /  dest += montant
--   Dépôt    : source += montant
--   Retrait  : source -= montant
CREATE OR REPLACE FUNCTION fn_update_solde_virement()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.type_action = 'virement' THEN
        UPDATE client SET solde = solde - NEW.montant_nouv WHERE n_compte = NEW.n_compte;
        IF NEW.n_compte_dest IS NOT NULL THEN
            UPDATE client SET solde = solde + NEW.montant_nouv WHERE n_compte = NEW.n_compte_dest;
        END IF;
    ELSIF NEW.type_action = 'depot' THEN
        UPDATE client SET solde = solde + NEW.montant_nouv WHERE n_compte = NEW.n_compte;
    ELSIF NEW.type_action = 'retrait' THEN
        UPDATE client SET solde = solde - NEW.montant_nouv WHERE n_compte = NEW.n_compte;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_update_solde ON virement;
CREATE TRIGGER trg_update_solde
    AFTER INSERT ON virement
    FOR EACH ROW EXECUTE FUNCTION fn_update_solde_virement();


-- ──────────────────────────────────────────────────────────────
--  3. DONNÉES DE DÉMONSTRATION
-- ──────────────────────────────────────────────────────────────

INSERT INTO client (n_compte, nomclient, solde) VALUES
    ('C001', 'Jean Dupont',    5000.00),
    ('C002', 'Marie Martin',  12500.50),
    ('C003', 'Ahmed Benali',   3200.00),
    ('C004', 'Sofia Randria',  8750.75),
    ('C005', 'Paul Leblanc',    950.25)
ON CONFLICT (n_compte) DO NOTHING;


-- ──────────────────────────────────────────────────────────────
--  4. UTILISATEURS  (mots de passe hashés SHA-256)
--     admin   → admin123
--     client1 → client1
--     client2 → client2
-- ──────────────────────────────────────────────────────────────

INSERT INTO utilisateur (login, password, role, n_compte, nom_affiche) VALUES
    ('admin',
     '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9',
     'admin', NULL, 'Administrateur'),
    ('client1',
     '1917e33407c28366c8e3b975b17e7374589312676b90229adb4ce6e58552e223',
     'client', 'C001', 'Jean Dupont'),
    ('client2',
     '3f455143e75d1e7fd659dea57023496da3bd9f2f8908d1e2ac32641cd819d3e3',
     'client', 'C002', 'Marie Martin')
ON CONFLICT (login) DO NOTHING;
