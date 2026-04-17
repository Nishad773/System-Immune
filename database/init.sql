-- Create services table
CREATE TABLE services (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    wait_time VARCHAR(50) NOT NULL,
    status VARCHAR(50) DEFAULT 'Available'
);

-- Create citizens table
CREATE TABLE citizens (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    service_requested VARCHAR(255) NOT NULL,
    application_status VARCHAR(50) NOT NULL
);

-- Seed services data
INSERT INTO services (name, wait_time) VALUES
    ('License Renewal', '5 mins'),
    ('Permit Application', '10 mins'),
    ('Birth Certificate', '15 mins');

-- Seed citizens data
INSERT INTO citizens (name, service_requested, application_status) VALUES
    ('John Smith', 'License', 'Completed'),
    ('Emma Johnson', 'Permit', 'Processing'),
    ('Michael Chen', 'Birth Cert', 'Pending'),
    ('Sarah Williams', 'License', 'Completed'),
    ('David Brown', 'Permit', 'Processing');
