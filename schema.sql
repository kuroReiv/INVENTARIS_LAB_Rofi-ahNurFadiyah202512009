CREATE DATABASE IF NOT EXISTS iventaris_lab
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE iventaris_lab;

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(60) NOT NULL UNIQUE,
  password VARCHAR(255) NOT NULL,
  display_name VARCHAR(120) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS categories (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(80) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS assets (
  id INT AUTO_INCREMENT PRIMARY KEY,
  code VARCHAR(40) NOT NULL UNIQUE,
  kind VARCHAR(80) NOT NULL,
  name VARCHAR(150) NOT NULL,
  quantity INT NOT NULL CHECK (quantity >= 0),
  unit VARCHAR(30) NOT NULL,
  purchase_date DATE NOT NULL,
  price DECIMAL(15,2) NOT NULL CHECK (price >= 0),
  `condition` VARCHAR(40) NOT NULL,
  location VARCHAR(120) NOT NULL,
  notes TEXT,
  useful_life INT DEFAULT 4,
  stock_in INT DEFAULT 0,
  stock_out INT DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_assets_kind(kind),
  INDEX idx_assets_name(name),
  CONSTRAINT fk_assets_category FOREIGN KEY(kind) REFERENCES categories(name)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS stock_history (
  id INT AUTO_INCREMENT PRIMARY KEY,
  asset_id INT NOT NULL,
  movement_type ENUM('Masuk','Keluar') NOT NULL,
  quantity INT NOT NULL CHECK (quantity > 0),
  note VARCHAR(255) DEFAULT '',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_stock_asset FOREIGN KEY(asset_id)
    REFERENCES assets(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS activity (
  id INT AUTO_INCREMENT PRIMARY KEY,
  action VARCHAR(40) NOT NULL,
  description VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

INSERT IGNORE INTO categories(name) VALUES
('Elektronik'), ('Peralatan Laboratorium'), ('Bahan Habis Pakai');

INSERT IGNORE INTO users(username,password,display_name)
VALUES ('admin','admin123','Administrator');
