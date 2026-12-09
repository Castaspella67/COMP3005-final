-- DROP ALL TABLES in order

-- INIT TABLES
-- CREATE TABLE IF NOT EXISTS students (
-- student_id SERIAL PRIMARY KEY,
-- name VARCHAR(100),
-- email VARCHAR(100) UNIQUE
-- );


-- CREATE TABLE users (
--     user_id SERIAL PRIMARY KEY,
--     email VARCHAR(255) UNIQUE NOT NULL,
--     password_hash TEXT NOT NULL,

--     role VARCHAR(20) NOT NULL
--         CHECK (role IN ('member', 'trainer', 'admin')),

-- );

CREATE TABLE goals (
    goal_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    goal_type VARCHAR(100) NOT NULL,
    target_value DECIMAL(10,2),
    current_value DECIMAL(10,2),
    unit VARCHAR(30),
    start_date DATE,
    target_date DATE,
    goal_status VARCHAR(20) DEFAULT 'active',

    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE health_metrics (
    metrics INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    metric_type VARCHAR(100) NOT NULL,
    metric_value DECIMAL(10,2) NOT NULL,
    unit VARCHAR(30),
    recorded_date DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(user_id)
);