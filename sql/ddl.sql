-- DROP ALL TABLES in order

-- INIT TABLES
CREATE TABLE IF NOT EXISTS students (
student_id SERIAL PRIMARY KEY,
name VARCHAR(100),
email VARCHAR(100) UNIQUE
);


CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,

    role VARCHAR(20) NOT NULL
        CHECK (role IN ('member', 'trainer', 'admin')),

);