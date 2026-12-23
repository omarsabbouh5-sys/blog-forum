-- nom d'utilisateur : o-h      mot de passe : omar w hamza wa3rin

SET NAMES utf8mb4;
DROP DATABASE IF EXISTS blog_forum;
CREATE DATABASE blog_forum CHARACTER SET utf8mb4;
USE blog_forum;


CREATE TABLE utilisateurs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom_utilisateur VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    mot_de_passe VARCHAR(255) NOT NULL,         
    role ENUM('membre', 'admin') NOT NULL DEFAULT 'membre'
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


INSERT INTO utilisateurs (id, nom_utilisateur, email, mot_de_passe, role)
VALUES (1, 'o-h', 'admin@thoughts.com', 'omar w hamza wa3rin', 'admin');


INSERT INTO categories (id, nom) VALUES
    (1, 'Général'),
    (2, 'Réflexions'),
    (3, 'Technologie'),
    (4, 'Éducation'),
    (5, 'Société'),
    (6, 'Culture');


CREATE OR REPLACE VIEW vue_articles AS
SELECT a.id, a.titre, a.contenu, a.date_creation,
       a.utilisateur_id, u.nom_utilisateur,
       a.categorie_id, c.nom AS categorie_nom,
       (SELECT COUNT(*) FROM commentaires co WHERE co.article_id = a.id) AS nb_commentaires
FROM articles a
LEFT JOIN utilisateurs u ON a.utilisateur_id = u.id
LEFT JOIN categories c ON a.categorie_id = c.id;

CREATE OR REPLACE VIEW vue_commentaires AS
SELECT co.id, co.contenu, co.date_creation, co.article_id,
       co.utilisateur_id, u.nom_utilisateur
FROM commentaires co
LEFT JOIN utilisateurs u ON co.utilisateur_id = u.id;


CREATE OR REPLACE VIEW vue_articles_commentes AS
SELECT a.id, a.titre, COUNT(co.id) AS nb_commentaires
FROM articles a
LEFT JOIN commentaires co ON co.article_id = a.id
GROUP BY a.id, a.titre;


DELIMITER |

CREATE TRIGGER defaut_categorie BEFORE INSERT ON articles
FOR EACH ROW
BEGIN
    IF NEW.categorie_id IS NULL THEN
        SET NEW.categorie_id = 1;
    END IF;
END |


CREATE TRIGGER verif_commentaire BEFORE INSERT ON commentaires
FOR EACH ROW
BEGIN
    IF CHAR_LENGTH(TRIM(NEW.contenu)) = 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Le commentaire ne peut pas être vide';
    END IF;
END |


CREATE PROCEDURE ajouter_commentaire(IN p_article_id INT, IN p_utilisateur_id INT, IN p_contenu TEXT)
BEGIN
    DECLARE nb INT DEFAULT 0;
    SELECT COUNT(*) INTO nb FROM articles WHERE id = p_article_id;
    IF nb = 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Article introuvable';
    ELSE
        INSERT INTO commentaires (contenu, utilisateur_id, article_id)
        VALUES (p_contenu, p_utilisateur_id, p_article_id);
    END IF;
END |

DELIMITER ;


INSERT INTO articles (titre, contenu, utilisateur_id, categorie_id)
VALUES ('Bienvenue sur Thoughts', 'Ceci est notre tout premier article. Partagez vos idées, discutez et commentez avec la communauté !', 1, 1);
CALL ajouter_commentaire(1, 1, 'Premier commentaire !');


CREATE USER IF NOT EXISTS 'blog_app'@'localhost' IDENTIFIED BY 'blog_app_pwd';
GRANT SELECT, INSERT, UPDATE, DELETE ON blog_forum.* TO 'blog_app'@'localhost';
GRANT EXECUTE ON blog_forum.* TO 'blog_app'@'localhost';   


CREATE USER IF NOT EXISTS 'blog_lecteur'@'localhost' IDENTIFIED BY 'lecteur_pwd';
GRANT SELECT ON blog_forum.vue_articles TO 'blog_lecteur'@'localhost';