CREATE DATABASE IF NOT EXISTS toyota_sense;
USE toyota_sense;

CREATE TABLE IF NOT EXISTS Sku (
    SKU_ID INT UNSIGNED NOT NULL AUTO_INCREMENT,
    Name VARCHAR(150) NOT NULL,
    Model_Year SMALLINT UNSIGNED NOT NULL,
    Starting_Price DECIMAL(10, 2) NOT NULL,
    Local_MPG DECIMAL(6, 2),
    Highway_MPG DECIMAL(6, 2),
    Fuel_Type VARCHAR(60) NOT NULL,
    Car_Engine VARCHAR(120) NOT NULL,
    Color VARCHAR(80) NOT NULL,
    Vehicle_Type VARCHAR(80) NOT NULL,
    Car_Image_Link VARCHAR(500),
    Rating DECIMAL(5, 2) NOT NULL DEFAULT 100,
    PRIMARY KEY (SKU_ID)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS Users (
    User_ID INT UNSIGNED NOT NULL AUTO_INCREMENT,
    Username VARCHAR(80) NOT NULL,
    Email VARCHAR(254) NOT NULL,
    Password_Hash VARCHAR(255) NOT NULL,
    Created_At TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (User_ID),
    UNIQUE KEY uq_users_username (Username),
    UNIQUE KEY uq_users_email (Email)
) ENGINE=InnoDB;

INSERT IGNORE INTO Sku
    (SKU_ID, Name, Model_Year, Starting_Price, Local_MPG, Highway_MPG,
     Fuel_Type, Car_Engine, Color, Vehicle_Type, Car_Image_Link, Rating)
VALUES
    (1, 'Tesla Model 3', 2024, 40990, 138, 126, 'Electric',
     'Dual Motor AWD', 'Pearl White', 'Electric Sedan', '/CarImages/1.png', 96),
    (2, 'Toyota Camry', 2024, 26420, 28, 39, 'Gasoline',
     '2.5L 4-Cylinder', 'Midnight Black', 'Sedan', '/CarImages/2.png', 92),
    (3, 'Honda CR-V', 2024, 29500, 28, 34, 'Gasoline',
     '1.5L Turbo', 'Sonic Gray', 'SUV', '/CarImages/3.png', 89);

DROP PROCEDURE IF EXISTS GetAllVehicles;
DROP PROCEDURE IF EXISTS GetCarsByCarEngine;
DROP PROCEDURE IF EXISTS GetCarsByFuelType;
DROP PROCEDURE IF EXISTS GetCarsByFilter;
DROP PROCEDURE IF EXISTS GetVehicleByScore;
DROP PROCEDURE IF EXISTS GetVehicleByScoreAdvanced;
DROP PROCEDURE IF EXISTS GetVehicleDetailsBySKU;

DELIMITER $$

CREATE PROCEDURE GetAllVehicles()
BEGIN
    SELECT * FROM Sku ORDER BY Rating DESC, SKU_ID;
END$$

CREATE PROCEDURE GetCarsByCarEngine(IN p_car_engine VARCHAR(120))
BEGIN
    SELECT * FROM Sku
    WHERE p_car_engine IS NULL
       OR TRIM(p_car_engine) = ''
       OR Car_Engine LIKE CONCAT('%', p_car_engine, '%')
    ORDER BY Rating DESC, SKU_ID;
END$$

CREATE PROCEDURE GetCarsByFuelType(IN p_fuel_type VARCHAR(60))
BEGIN
    SELECT * FROM Sku
    WHERE p_fuel_type IS NULL
       OR TRIM(p_fuel_type) = ''
       OR FIND_IN_SET(Fuel_Type, REPLACE(p_fuel_type, ', ', ',')) > 0
    ORDER BY Rating DESC, SKU_ID;
END$$

CREATE PROCEDURE GetCarsByFilter(
    IN p_min_price DECIMAL(10, 2),
    IN p_max_price DECIMAL(10, 2),
    IN p_color_combo TEXT,
    IN p_vehicle_type TEXT
)
BEGIN
    SELECT * FROM Sku
    WHERE (p_min_price IS NULL OR Starting_Price >= p_min_price)
      AND (p_max_price IS NULL OR Starting_Price <= p_max_price)
      AND (COALESCE(TRIM(p_color_combo), '') = ''
           OR LOWER(Color) REGEXP CONCAT(
               '(^|[^a-z0-9])(',
               REPLACE(REPLACE(LOWER(p_color_combo), ', ', ','), ',', '|'),
               ')([^a-z0-9]|$)'
           ))
      AND (COALESCE(TRIM(p_vehicle_type), '') = ''
           OR FIND_IN_SET(Vehicle_Type, REPLACE(p_vehicle_type, ', ', ',')) > 0)
    ORDER BY Rating DESC, SKU_ID;
END$$

CREATE PROCEDURE GetVehicleByScore(
    IN p_colors TEXT,
    IN p_vehicle_type TEXT,
    IN p_min_price DECIMAL(10, 2),
    IN p_max_price DECIMAL(10, 2)
)
BEGIN
    SELECT * FROM Sku
    WHERE (p_min_price IS NULL OR Starting_Price >= p_min_price)
      AND (p_max_price IS NULL OR Starting_Price <= p_max_price)
      AND (COALESCE(TRIM(p_colors), '') = ''
           OR LOWER(Color) REGEXP CONCAT(
               '(^|[^a-z0-9])(',
               REPLACE(REPLACE(LOWER(p_colors), ', ', ','), ',', '|'),
               ')([^a-z0-9]|$)'
           ))
      AND (COALESCE(TRIM(p_vehicle_type), '') = ''
           OR FIND_IN_SET(Vehicle_Type, REPLACE(p_vehicle_type, ', ', ',')) > 0)
    ORDER BY Rating DESC, SKU_ID;
END$$

CREATE PROCEDURE GetVehicleByScoreAdvanced(
    IN p_colors TEXT,
    IN p_vehicle_type TEXT,
    IN p_min_price DECIMAL(10, 2),
    IN p_max_price DECIMAL(10, 2),
    IN p_fuel_type TEXT,
    IN p_local_mpg DECIMAL(6, 2),
    IN p_highway_mpg DECIMAL(6, 2),
    IN p_model_year SMALLINT
)
BEGIN
    SELECT * FROM Sku
    WHERE (p_min_price IS NULL OR Starting_Price >= p_min_price)
      AND (p_max_price IS NULL OR Starting_Price <= p_max_price)
      AND (COALESCE(TRIM(p_colors), '') = ''
           OR LOWER(Color) REGEXP CONCAT(
               '(^|[^a-z0-9])(',
               REPLACE(REPLACE(LOWER(p_colors), ', ', ','), ',', '|'),
               ')([^a-z0-9]|$)'
           ))
      AND (COALESCE(TRIM(p_vehicle_type), '') = ''
           OR FIND_IN_SET(Vehicle_Type, REPLACE(p_vehicle_type, ', ', ',')) > 0)
      AND (COALESCE(TRIM(p_fuel_type), '') = ''
           OR FIND_IN_SET(Fuel_Type, REPLACE(p_fuel_type, ', ', ',')) > 0)
      AND (p_local_mpg IS NULL OR Local_MPG >= p_local_mpg)
      AND (p_highway_mpg IS NULL OR Highway_MPG >= p_highway_mpg)
      AND (p_model_year IS NULL OR Model_Year = p_model_year)
    ORDER BY Rating DESC, SKU_ID;
END$$

CREATE PROCEDURE GetVehicleDetailsBySKU(IN p_sku_ids TEXT)
BEGIN
    SELECT * FROM Sku
    WHERE FIND_IN_SET(CAST(SKU_ID AS CHAR), REPLACE(p_sku_ids, ', ', ',')) > 0
    ORDER BY SKU_ID;
END$$

DELIMITER ;
