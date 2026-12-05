-- =====================================================================
--  SmartParcel - Script de création de la base de données (PostgreSQL)
--  Issu du MLD : 16 tables, PK, FK, contraintes UNIQUE et CHECK
-- =====================================================================

DROP SCHEMA IF EXISTS smartparcel CASCADE;
CREATE SCHEMA smartparcel;
SET search_path TO smartparcel;

-- ---------------------------------------------------------------------
-- A. Utilisateurs et acteurs
-- ---------------------------------------------------------------------
CREATE TABLE utilisateur (
    id_utilisateur  SERIAL PRIMARY KEY,
    nom             VARCHAR(100) NOT NULL,
    email           VARCHAR(150) NOT NULL UNIQUE,
    mot_de_passe    VARCHAR(255) NOT NULL,          -- mot de passe haché
    role            VARCHAR(30)  NOT NULL
        CHECK (role IN ('ADMIN','COMMERCANT','EXPLOITANT','AGENT_HUB','LIVREUR','FINANCE'))
);

CREATE TABLE commercant (
    id_commercant   SERIAL PRIMARY KEY,
    nom             VARCHAR(150) NOT NULL,
    telephone       VARCHAR(20),
    email           VARCHAR(150) UNIQUE,
    adresse         TEXT
);

CREATE TABLE client (
    id_client       SERIAL PRIMARY KEY,
    nom             VARCHAR(150) NOT NULL,
    telephone       VARCHAR(20)  NOT NULL,
    email           VARCHAR(150),
    adresse         TEXT         NOT NULL
);

CREATE TABLE livreur (
    id_livreur      SERIAL PRIMARY KEY,
    telephone       VARCHAR(20)  NOT NULL,
    numero_permis   VARCHAR(30)  NOT NULL UNIQUE,
    id_utilisateur  INT NOT NULL UNIQUE
        REFERENCES utilisateur(id_utilisateur)
);

-- ---------------------------------------------------------------------
-- B. Ressources de transport
-- ---------------------------------------------------------------------
CREATE TABLE hub (
    id_hub          SERIAL PRIMARY KEY,
    nom             VARCHAR(100) NOT NULL,
    adresse         TEXT         NOT NULL
);

CREATE TABLE vehicule (
    id_vehicule     SERIAL PRIMARY KEY,
    immatriculation VARCHAR(20)  NOT NULL UNIQUE,
    capacite_poids  NUMERIC(8,2) NOT NULL CHECK (capacite_poids  > 0),  -- kg
    capacite_volume NUMERIC(8,3) NOT NULL CHECK (capacite_volume > 0)   -- m3
);

CREATE TABLE tournee (
    id_tournee      SERIAL PRIMARY KEY,
    date_debut      TIMESTAMP NOT NULL,
    date_fin        TIMESTAMP,
    statut          VARCHAR(20) NOT NULL DEFAULT 'PLANIFIEE'
        CHECK (statut IN ('PLANIFIEE','EN_COURS','CLOTUREE','ANNULEE')),
    id_livreur      INT NOT NULL REFERENCES livreur(id_livreur),
    id_vehicule     INT NOT NULL REFERENCES vehicule(id_vehicule),
    CHECK (date_fin IS NULL OR date_fin >= date_debut)
);

-- ---------------------------------------------------------------------
-- C. Commandes et colis
-- ---------------------------------------------------------------------
CREATE TABLE commande (
    id_commande       SERIAL PRIMARY KEY,
    date_creation     TIMESTAMP NOT NULL DEFAULT NOW(),
    statut            VARCHAR(20) NOT NULL DEFAULT 'CREEE'
        CHECK (statut IN ('CREEE','VALIDEE','EN_COURS','TERMINEE','ANNULEE')),
    montant_transport NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (montant_transport >= 0),
    montant_cod       NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (montant_cod >= 0),
    id_commercant     INT NOT NULL REFERENCES commercant(id_commercant),
    id_client         INT NOT NULL REFERENCES client(id_client)
);

CREATE TABLE colis (
    id_colis        SERIAL PRIMARY KEY,
    code_qr         VARCHAR(64)  NOT NULL UNIQUE,      -- RG : QR unique
    poids           NUMERIC(8,2) NOT NULL CHECK (poids  > 0),
    volume          NUMERIC(8,3) NOT NULL CHECK (volume > 0),
    statut          VARCHAR(20)  NOT NULL DEFAULT 'CREE'
        CHECK (statut IN ('CREE','COLLECTE','EN_HUB','EN_TRANSIT','EN_LIVRAISON',
                          'LIVRE','ECHEC','EN_RETOUR','RETOURNE')),
    nb_tentatives   INT NOT NULL DEFAULT 0 CHECK (nb_tentatives >= 0),
    id_commande     INT NOT NULL REFERENCES commande(id_commande) ON DELETE CASCADE
);

CREATE TABLE evenement_statut (                         -- traçabilité horodatée
    id_evenement    SERIAL PRIMARY KEY,
    date_heure      TIMESTAMP   NOT NULL DEFAULT NOW(),
    ancien_statut   VARCHAR(20),
    nouveau_statut  VARCHAR(20) NOT NULL,
    motif           TEXT,
    id_colis        INT NOT NULL REFERENCES colis(id_colis) ON DELETE CASCADE
);

CREATE TABLE passage_hub (                              -- historique hubs
    id_passage      SERIAL PRIMARY KEY,
    date_entree     TIMESTAMP NOT NULL DEFAULT NOW(),
    date_sortie     TIMESTAMP,
    id_colis        INT NOT NULL REFERENCES colis(id_colis),
    id_hub          INT NOT NULL REFERENCES hub(id_hub),
    CHECK (date_sortie IS NULL OR date_sortie >= date_entree)
);

CREATE TABLE affectation_tournee (                      -- historique tournées
    id_affectation     SERIAL PRIMARY KEY,
    date_affectation   TIMESTAMP NOT NULL DEFAULT NOW(),
    statut_affectation VARCHAR(20) NOT NULL DEFAULT 'ACTIVE'
        CHECK (statut_affectation IN ('ACTIVE','LIVREE','ECHEC','ANNULEE')),
    id_colis           INT NOT NULL REFERENCES colis(id_colis),
    id_tournee         INT NOT NULL REFERENCES tournee(id_tournee)
);
-- Un colis ne peut avoir qu'une seule affectation ACTIVE à la fois
CREATE UNIQUE INDEX uq_affectation_active
    ON affectation_tournee(id_colis) WHERE statut_affectation = 'ACTIVE';

-- ---------------------------------------------------------------------
-- D. Finance
-- ---------------------------------------------------------------------
CREATE TABLE remise_cod (
    id_remise       SERIAL PRIMARY KEY,
    date_remise     TIMESTAMP NOT NULL DEFAULT NOW(),
    montant_remis   NUMERIC(10,2) NOT NULL CHECK (montant_remis >= 0),
    statut          VARCHAR(20) NOT NULL DEFAULT 'A_RAPPROCHER'
        CHECK (statut IN ('A_RAPPROCHER','CONFORME','ECART')),
    id_tournee      INT NOT NULL UNIQUE REFERENCES tournee(id_tournee)  -- 1 remise / tournée
);

CREATE TABLE reversement (
    id_reversement        SERIAL PRIMARY KEY,
    date_reversement      TIMESTAMP,
    montant               NUMERIC(10,2) NOT NULL CHECK (montant >= 0),
    statut                VARCHAR(20) NOT NULL DEFAULT 'A_VALIDER'
        CHECK (statut IN ('A_VALIDER','VALIDE','EFFECTUE')),
    reference_transaction VARCHAR(64) UNIQUE,
    id_commercant         INT NOT NULL REFERENCES commercant(id_commercant)
);

CREATE TABLE paiement_cod (                -- COD séparé du chiffre d'affaires
    id_paiement     SERIAL PRIMARY KEY,
    montant         NUMERIC(10,2) NOT NULL CHECK (montant > 0),
    mode_paiement   VARCHAR(20) NOT NULL CHECK (mode_paiement IN ('ESPECES','TERMINAL')),
    date_paiement   TIMESTAMP NOT NULL DEFAULT NOW(),
    statut          VARCHAR(20) NOT NULL DEFAULT 'ENCAISSE'
        CHECK (statut IN ('ENCAISSE','REMIS','REVERSE')),
    id_colis        INT NOT NULL UNIQUE REFERENCES colis(id_colis),
    id_remise       INT REFERENCES remise_cod(id_remise),        -- facultatif
    id_reversement  INT REFERENCES reversement(id_reversement)   -- facultatif
);

CREATE TABLE facture (
    id_facture      SERIAL PRIMARY KEY,
    date_emission   DATE NOT NULL DEFAULT CURRENT_DATE,
    montant_total   NUMERIC(10,2) NOT NULL CHECK (montant_total >= 0),
    statut          VARCHAR(20) NOT NULL DEFAULT 'EMISE'
        CHECK (statut IN ('EMISE','PAYEE','ANNULEE')),
    id_commercant   INT NOT NULL REFERENCES commercant(id_commercant)
);

-- =====================================================================
--  Jeu de données de test
-- =====================================================================
INSERT INTO utilisateur (nom, email, mot_de_passe, role) VALUES
 ('Admin',          'admin@smartparcel.ma',   'hash', 'ADMIN'),
 ('Youssef Livreur','youssef@smartparcel.ma', 'hash', 'LIVREUR');

INSERT INTO commercant (nom, telephone, email, adresse) VALUES
 ('Boutique Atlas', '0600000001', 'atlas@shop.ma', 'Casablanca, Maarif');

INSERT INTO client (nom, telephone, adresse) VALUES
 ('Sara Alaoui', '0611111111', 'Rabat, Agdal, Rue 12');

INSERT INTO livreur (telephone, numero_permis, id_utilisateur) VALUES
 ('0622222222', 'P-123456', 2);

INSERT INTO hub (nom, adresse) VALUES ('Hub Casablanca', 'Zone industrielle Ain Sebaa');
INSERT INTO vehicule (immatriculation, capacite_poids, capacite_volume) VALUES ('12345-A-1', 800, 6);

INSERT INTO commande (montant_transport, montant_cod, id_commercant, id_client)
VALUES (35.00, 250.00, 1, 1);

INSERT INTO colis (code_qr, poids, volume, id_commande) VALUES ('SP-QR-000001', 2.5, 0.010, 1);

INSERT INTO tournee (date_debut, id_livreur, id_vehicule) VALUES (NOW(), 1, 1);
INSERT INTO passage_hub (id_colis, id_hub) VALUES (1, 1);
INSERT INTO affectation_tournee (id_colis, id_tournee) VALUES (1, 1);

INSERT INTO evenement_statut (ancien_statut, nouveau_statut, id_colis) VALUES
 ('CREE', 'COLLECTE', 1), ('COLLECTE', 'EN_HUB', 1), ('EN_HUB', 'LIVRE', 1);
UPDATE colis SET statut = 'LIVRE', nb_tentatives = 1 WHERE id_colis = 1;

INSERT INTO remise_cod (montant_remis, id_tournee) VALUES (250.00, 1);
INSERT INTO paiement_cod (montant, mode_paiement, id_colis, id_remise) VALUES (250.00, 'ESPECES', 1, 1);

-- =====================================================================
--  Requêtes de vérification
-- =====================================================================
-- 1) Suivi d'un colis (historique des statuts)
SELECT c.code_qr, e.date_heure, e.ancien_statut, e.nouveau_statut
FROM colis c JOIN evenement_statut e ON e.id_colis = c.id_colis
WHERE c.code_qr = 'SP-QR-000001' ORDER BY e.date_heure;

-- 2) Rapprochement COD par tournée : attendu vs remis
SELECT t.id_tournee,
       COALESCE(SUM(p.montant),0) AS cod_attendu,
       r.montant_remis,
       r.montant_remis - COALESCE(SUM(p.montant),0) AS ecart
FROM tournee t
LEFT JOIN affectation_tournee a ON a.id_tournee = t.id_tournee
LEFT JOIN paiement_cod p        ON p.id_colis   = a.id_colis
LEFT JOIN remise_cod r          ON r.id_tournee = t.id_tournee
GROUP BY t.id_tournee, r.montant_remis;
