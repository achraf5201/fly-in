CREATE TABLE Categorie (
    id_categorie INT PRIMARY KEY,
    nom_categorie VARCHAR(255)
);

CREATE TABLE Fournisseur (
    id_fournisseur INT PRIMARY KEY,
    nom_fournisseur VARCHAR(255)
);

CREATE TABLE Magasin (
    id_magasin INT PRIMARY KEY,
    ville VARCHAR(255)
);

CREATE TABLE Client (
    id_client INT PRIMARY KEY,
    nom VARCHAR(255),
    type_client VARCHAR(50),
    CONSTRAINT chk_type_client CHECK (type_client IN ('particulier', 'societe'))
);

-- Tables principales avec clés étrangères
CREATE TABLE Produit (
    reference VARCHAR(50) PRIMARY KEY,
    nom VARCHAR(255),
    marque VARCHAR(255),
    prix_vente DECIMAL(10, 2), 
    description TEXT, -- Peut être NULL comme précisé ("éventuellement")
    id_categorie INT,
    FOREIGN KEY (id_categorie) REFERENCES Categorie(id_categorie)
);

CREATE TABLE Facture (
    id_facture INT PRIMARY KEY,
    date_facture DATE,
    id_client INT,
    id_magasin INT,
    FOREIGN KEY (id_client) REFERENCES Client(id_client),
    FOREIGN KEY (id_magasin) REFERENCES Magasin(id_magasin)
);

-- Tables d'association (Gestion des stocks, fournisseurs et lignes de facture)
CREATE TABLE Fournit (
    id_fournisseur INT,
    reference_produit VARCHAR(50),
    prix_achat DECIMAL(10, 2),
    PRIMARY KEY (id_fournisseur, reference_produit),
    FOREIGN KEY (id_fournisseur) REFERENCES Fournisseur(id_fournisseur),
    FOREIGN KEY (reference_produit) REFERENCES Produit(reference)
);

CREATE TABLE Stock (
    id_magasin INT,
    reference_produit VARCHAR(50),
    quantite INT,
    PRIMARY KEY (id_magasin, reference_produit),
    FOREIGN KEY (id_magasin) REFERENCES Magasin(id_magasin),
    FOREIGN KEY (reference_produit) REFERENCES Produit(reference),
    CONSTRAINT chk_quantite CHECK (quantite >= 0)
);

CREATE TABLE LigneFacture (
    id_facture INT,
    reference_produit VARCHAR(50),
    quantite_vendue INT,
    prix_unitaire DECIMAL(10, 2),
    PRIMARY KEY (id_facture, reference_produit),
    FOREIGN KEY (id_facture) REFERENCES Facture(id_facture),
    FOREIGN KEY (reference_produit) REFERENCES Produit(reference),
    CONSTRAINT chk_quantite_vendue CHECK (quantite_vendue > 0)
);
-- Insertion des magasins (Casablanca, Rabat, Marrakech)
INSERT INTO Magasin (id_magasin, ville) VALUES
(1, 'Casablanca'),
(2, 'Rabat'),
(3, 'Marrakech');

-- Insertion des catégories informatiques
INSERT INTO Categorie (id_categorie, nom_categorie) VALUES
(1, 'PC Portables'),
(2, 'PC de bureau'),
(3, 'Imprimantes'),
(4, 'Accessoires et Périphériques');

-- Insertion des fournisseurs
INSERT INTO Fournisseur (id_fournisseur, nom_fournisseur) VALUES
(1, 'DistriTech Maroc'),
(2, 'HP Grossiste'),
(3, 'Global IT Supply');

-- Insertion des clients
INSERT INTO Client (id_client, nom, type_client) VALUES
(1, 'Karim Benali', 'particulier'),
(2, 'WebAgency SARL', 'societe'),
(3, 'Sara Idrissi', 'particulier');

-- Insertion des produits informatiques
INSERT INTO Produit (reference, nom, marque, prix_vente, description, id_categorie) VALUES
('REF-LP01', 'ThinkPad T14', 'Lenovo', 12500.00, 'PC Portable Core i7, 16Go RAM, 512Go SSD', 1),
('REF-DT01', 'OptiPlex 7080', 'Dell', 8900.00, 'Unité centrale professionnelle', 2),
('REF-PR01', 'LaserJet Pro', 'HP', 2200.00, 'Imprimante laser multifonction', 3),
('REF-MS01', 'MX Master 3', 'Logitech', 1100.00, 'Souris sans fil ergonomique', 4);

-- Un même produit proposé par plusieurs fournisseurs avec des prix d'achat différents
INSERT INTO Fournit (id_fournisseur, reference_produit, prix_achat) VALUES
(1, 'REF-LP01', 9500.00),
(3, 'REF-LP01', 9400.00), -- Global IT Supply le vend moins cher
(2, 'REF-PR01', 1500.00),
(1, 'REF-MS01', 750.00);

-- Chaque magasin possède son propre stock pour chaque produit
INSERT INTO Stock (id_magasin, reference_produit, quantite) VALUES
(1, 'REF-LP01', 20), -- Stock à Casablanca
(2, 'REF-LP01', 5),  -- Stock à Rabat
(3, 'REF-LP01', 0),  -- Rupture de stock à Marrakech
(1, 'REF-PR01', 12),
(2, 'REF-MS01', 30);

-- Émission des factures
INSERT INTO Facture (id_facture, date_facture, id_client, id_magasin) VALUES
(1, '2026-06-10', 2, 1), -- Facture pour l'entreprise WebAgency, émise par Casa
(2, '2026-06-12', 1, 2); -- Facture pour Karim, émise par Rabat

-- Lignes de facture composant la commande
INSERT INTO LigneFacture (id_facture, reference_produit, quantite_vendue, prix_unitaire) VALUES
(1, 'REF-LP01', 3, 12000.00), -- WebAgency achète 3 PC (prix négocié à 12000 au lieu de 12500)
(1, 'REF-MS01', 3, 1100.00),  -- et 3 souris
(2, 'REF-PR01', 1, 2200.00);  -- Karim achète 1 imprimante


-- ALTER TABLE stock
-- add CONSTRAINT quantite_positif check (quantite >= 0);

-- ALTER TABLE produit 
-- add date_creation datetime;

-- SELECT * FROM produit

-- SELECT * from produit where prix_vente > 5000

-- SELECT * from Client where type_client = 'societe'

-- SELECT * FROM Categorie
-- join produit on produit.id_categorie = Categorie.id_categorie

-- SELECT *, c.nom, m.ville From facture
-- join Client c on facture.id_client = c.id_client
-- join magasin m on facture.id_magasin = m.id_magasin

-- SELECT lf.id_facture, lf.prix_unitaire, lf.quantite_vendue, p.nom FROM LigneFacture lf
-- join produit p on lf.reference_produit = p.reference

-- SELECT * from stock
-- join magasin m on m.id_magasin = stock.id_magasin
-- join produit p on p.reference = stock.reference_produit

SELECT id_facture, sum(quantite_vendue * prix_unitaire)
from LigneFacture
GROUP BY id_facture