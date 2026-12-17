SET NAMES utf8mb4;
DROP DATABASE IF EXISTS blog_forum;
CREATE DATABASE blog_forum CHARACTER SET utf8mb4;
USE blog_forum;

CREATE TABLE utilisateurs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom_utilisateur VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    mot_de_passe VARCHAR(255) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(50) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE articles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    titre VARCHAR(150) NOT NULL,
    contenu TEXT NOT NULL,
    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    utilisateur_id INT,
    categorie_id INT,
    FOREIGN KEY (utilisateur_id) REFERENCES utilisateurs (id) ON DELETE CASCADE,
    FOREIGN KEY (categorie_id) REFERENCES categories (id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE commentaires (
    id INT AUTO_INCREMENT PRIMARY KEY,
    contenu TEXT NOT NULL,
    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    utilisateur_id INT,
    article_id INT NOT NULL,
    FOREIGN KEY (utilisateur_id) REFERENCES utilisateurs (id) ON DELETE CASCADE,
    FOREIGN KEY (article_id) REFERENCES articles (id)
) ENGINE=InnoDB;

INSERT INTO utilisateurs (id, nom_utilisateur, email, mot_de_passe)
VALUES (1, 'Admin', 'admin@test.com', '1234');
INSERT INTO categories (id, nom) VALUES (1, 'Général'), (2, 'Python'), (3, 'Base de données');

