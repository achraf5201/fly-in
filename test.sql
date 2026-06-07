CREATE TABLE Categorie (
    id_categorie INT PRIMARY KEY,
    nom VARCHAR(100) NOT NULL
);

CREATE TABLE Auteur (
    id_auteur INT PRIMARY KEY,
    nom VARCHAR(100) NOT NULL
);

CREATE TABLE Livre (
    id_livre INT PRIMARY KEY,
    titre VARCHAR(255) NOT NULL,
    id_categorie INT,
    FOREIGN KEY (id_categorie) REFERENCES Categorie(id_categorie)
);

CREATE TABLE Livre_Auteur (
    id_livre INT,
    id_auteur INT,
    PRIMARY KEY (id_livre, id_auteur),
    FOREIGN KEY (id_livre) REFERENCES Livre(id_livre),
    FOREIGN KEY (id_auteur) REFERENCES Auteur(id_auteur)
);

CREATE TABLE Emprunt (
    id_emprunt INT PRIMARY KEY,
    id_livre INT,
    date_emprunt DATE NOT NULL,
    date_retour DATE,
    FOREIGN KEY (id_livre) REFERENCES Livre(id_livre)
);

-- Exemples pour la table Categorie
INSERT INTO Categorie (id_categorie, nom) VALUES
(1, 'Roman'),
(2, 'Science-Fiction'),
(3, 'Informatique'),
(4, 'action');

-- Exemples pour la table Auteur
INSERT INTO Auteur (id_auteur, nom) VALUES
(1, 'Victor Hugo'),
(2, 'Isaac Asimov'),
(3, 'Dennis Ritchie'),
(4, 'achraf'),
(5, 'marwan');

-- Exemples pour la table Livre
INSERT INTO Livre (id_livre, titre, id_categorie) VALUES
(101, 'Les Misérables', 1),
(102, 'Fondation', 2),
(103, 'The C Programming Language', 3),
(104, 'Notre-Dame de Paris', 1);

-- Exemples pour la table Livre_Auteur
INSERT INTO Livre_Auteur (id_livre, id_auteur) VALUES
(101, 1),
(102, 2),
(103, 3),
(104, 1),
(NULL, 5),
(NULL, 4);

-- Exemples pour la table Emprunt
INSERT INTO Emprunt (id_emprunt, id_livre, date_emprunt, date_retour) VALUES
(1001, 101, '2024-01-15', '2024-02-01'),
(1002, 103, '2024-05-10', NULL),
(99, 102, '2024-06-01', '2024-06-15'),
(1, 101, '2024-10-15', '2024-12-01'),
(2, 102, '2024-11-15', '2024-12-01');


.headers on
.mode column


