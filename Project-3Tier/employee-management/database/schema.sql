CREATE SEQUENCE IF NOT EXISTS employee_code_seq
START WITH 104
INCREMENT BY 1;

CREATE TABLE IF NOT EXISTS employees (
    employee_code VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    department VARCHAR(100) NOT NULL,
    role VARCHAR(100) NOT NULL
);

INSERT INTO employees
    (employee_code, name, email, department, role)
VALUES
    ('EMP101', 'Rahul Sharma', 'rahul@example.com', 'DevOps', 'DevOps Engineer'),
    ('EMP102', 'Priya Kumar', 'priya@example.com', 'Development', 'Software Developer'),
    ('EMP103', 'Amit Verma', 'amit@example.com', 'Testing', 'QA Engineer')
ON CONFLICT DO NOTHING;