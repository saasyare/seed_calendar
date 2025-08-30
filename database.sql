-- Create database
CREATE DATABASE IF NOT EXISTS seed_calendar;
USE seed_calendar;

-- Create users table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    password VARCHAR(200) NOT NULL
);

-- Create crops table
CREATE TABLE IF NOT EXISTS crops (
    id INT AUTO_INCREMENT PRIMARY KEY,
    crop_name VARCHAR(100) NOT NULL,
    planting_month_start INT NOT NULL,
    planting_month_end INT NOT NULL,
    harvest_time_days INT NOT NULL
);

-- Create user_crops table
CREATE TABLE IF NOT EXISTS user_crops (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    crop_id INT NOT NULL,
    planting_date DATE NOT NULL,
    harvest_date DATE NOT NULL,
    notes TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (crop_id) REFERENCES crops(id)
);
